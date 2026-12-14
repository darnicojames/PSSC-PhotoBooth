import os
import sys
import socket
import threading
import time
import traceback
import urllib.request
import webbrowser

# Allow music playback & camera/audio inside WebView2 without extra gesture prompts
os.environ.setdefault(
    "WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS",
    "--autoplay-policy=no-user-gesture-required"
)

import database


def _setup_logging():
    log_dir = os.path.join(database.get_data_dir(), "logs")
    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, "startup.log")
    log_fp = open(log_path, "a", encoding="utf-8", buffering=1)
    if getattr(sys, "frozen", False):
        sys.stdout = log_fp
        sys.stderr = log_fp
    print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Starting PSSC PhotoBooth Desktop App", flush=True)
    return log_path


def _find_free_port(preferred=5000):
    env_port = os.environ.get("PORT", "").strip()
    if env_port:
        try:
            return int(env_port)
        except ValueError:
            pass
    for candidate in (preferred, 0):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", candidate))
                return s.getsockname()[1]
            except OSError:
                continue
    return preferred


def _wait_for_server(port, timeout_sec=15.0):
    deadline = time.time() + timeout_sec
    url = f"http://127.0.0.1:{port}/api/heartbeat"
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1.0) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.1)
    return False


def _install_edge_permission_hook():
    try:
        from webview.platforms import edgechromium
        from Microsoft.Web.WebView2.Core import CoreWebView2PermissionState

        orig_ready = edgechromium.EdgeChrome.on_webview_ready

        def _on_permission_requested(sender, args):
            try:
                args.State = CoreWebView2PermissionState.Allow
                args.Handled = True
            except Exception:
                pass

        def _wrapped_on_webview_ready(self, sender, args):
            orig_ready(self, sender, args)
            try:
                if getattr(args, "IsSuccess", False) and getattr(sender, "CoreWebView2", None) is not None:
                    sender.CoreWebView2.PermissionRequested += _on_permission_requested
            except Exception as exc:
                print("Permission hook attach notice:", exc, flush=True)

        edgechromium.EdgeChrome.on_webview_ready = _wrapped_on_webview_ready
    except Exception as exc:
        print("Permission hook setup notice:", exc, flush=True)


def main():
    log_path = _setup_logging()
    try:
        import webview
        import app as app_module

        _install_edge_permission_hook()
        port = _find_free_port(5000)

        def run_flask():
            app_module.app.run(
                host="127.0.0.1",
                port=port,
                debug=False,
                use_reloader=False,
                threaded=True,
            )

        flask_thread = threading.Thread(target=run_flask, daemon=True)
        flask_thread.start()

        if not _wait_for_server(port, timeout_sec=15.0):
            raise RuntimeError(f"Timed out waiting for local Flask server on port {port}")

        state = {
            "main_window": None,
            "guest_window": None,
            "main_fs": False,
            "guest_fs": False,
        }
        guest_lock = threading.Lock()

        class DesktopBridge:
            def open_guest_screen(self):
                with guest_lock:
                    existing = state.get("guest_window")
                    if existing is not None:
                        return True
                    try:
                        screens = webview.screens or []
                        target_screen = screens[1] if len(screens) >= 2 else None
                        guest_kwargs = {
                            "title": "PSSC PhotoBooth · Guest Screen",
                            "url": f"http://127.0.0.1:{port}/guest",
                            "width": 1120,
                            "height": 720,
                            "min_size": (860, 560),
                            "background_color": "#06100c",
                            "focus": len(screens) >= 2,
                        }
                        if target_screen is not None:
                            guest_kwargs["screen"] = target_screen
                        else:
                            guest_kwargs["x"] = 90
                            guest_kwargs["y"] = 70

                        gw = webview.create_window(**guest_kwargs)
                        state["guest_window"] = gw

                        def on_guest_closed():
                            state["guest_window"] = None
                            state["guest_fs"] = False

                        gw.events.closed += on_guest_closed
                        return True
                    except Exception as exc:
                        print("Guest window error:", exc, flush=True)
                        return False

            def toggle_fullscreen(self):
                mw = state.get("main_window")
                if mw is not None:
                    mw.toggle_fullscreen()
                    state["main_fs"] = not state["main_fs"]
                return state["main_fs"]

            def toggle_guest_fullscreen(self):
                gw = state.get("guest_window")
                if gw is not None:
                    gw.toggle_fullscreen()
                    state["guest_fs"] = not state["guest_fs"]
                return state["guest_fs"]

            def open_external_url(self, url):
                if isinstance(url, str) and url.startswith(("http://", "https://")):
                    webbrowser.open(url)
                    return True
                return False

        bridge = DesktopBridge()

        main_window = webview.create_window(
            title="PSSC PhotoBooth · Christmas Edition",
            url=f"http://127.0.0.1:{port}/",
            width=1366,
            height=840,
            min_size=(1024, 680),
            js_api=bridge,
            background_color="#06100c",
            confirm_close=False,
        )
        state["main_window"] = main_window

        def close_splash():
            try:
                import pyi_splash
                pyi_splash.close()
            except Exception:
                pass

        def on_main_shown():
            close_splash()
            if os.environ.get("PSSC_NO_AUTO_GUEST") != "1":
                threading.Timer(0.6, bridge.open_guest_screen).start()

        def on_main_closed():
            gw = state.get("guest_window")
            if gw is not None:
                try:
                    gw.destroy()
                except Exception:
                    pass
            os._exit(0)

        main_window.events.shown += on_main_shown
        main_window.events.closed += on_main_closed

        bundle_icon = os.path.join(database.get_bundle_dir(), "pssc_icon.ico")
        icon_arg = bundle_icon if os.path.isfile(bundle_icon) else None
        profile_dir = os.path.join(database.get_data_dir(), "webview_profile")
        os.makedirs(profile_dir, exist_ok=True)

        webview.start(
            gui="edgechromium",
            debug=(os.environ.get("PSSC_DEBUG") == "1"),
            private_mode=False,
            storage_path=profile_dir,
            icon=icon_arg,
        )
    except Exception:
        err_text = traceback.format_exc()
        print(err_text, flush=True)
        try:
            import pyi_splash
            pyi_splash.close()
        except Exception:
            pass
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(
                0,
                f"PSSC PhotoBooth could not start.\nCheck log: {log_path}\n\n{err_text[:600]}",
                "PSSC PhotoBooth Startup Error",
                0x10,
            )
        except Exception:
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()
