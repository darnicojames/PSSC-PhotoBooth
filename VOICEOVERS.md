# Christmas Voiceovers

All booth voice prompts are generated with **ElevenLabs** using the **Jessica** voice
(`cgSgspJ2msm6clMCkdW9`). Audio files live in `static/audio/` (git-ignored) and are
embedded into the desktop build by `build_exe.py`.

Voice: eleven_v3 for the main prompts, eleven_multilingual_v2 for the short
countdown clips (v3 inserts long pauses that overrun the 3-second countdown).
Loudness is normalised to roughly -19 LUFS.

## Lines

| Category | File | Spoken line |
| --- | --- | --- |
| Welcome | `xmas_welcome_1.mp3` | Ho ho ho! Merry Christmas! Come on in and let's make some holiday magic! |
| Welcome | `xmas_welcome_2.mp3` | Season's greetings! Welcome to the Christmas booth! Big smiles and lots of sparkle! |
| Welcome | `xmas_welcome_3.mp3` | Jingle all the way in! Grab your friends and let's capture merry memories! |
| Photo 2 cue | `xmas_photo2_1.mp3` | Beautiful! Picture two! Bring on the Christmas cheer and your brightest smile! |
| Photo 2 cue | `xmas_photo2_2.mp3` | Lovely shot! Next one coming up! Grab a prop and shine like a Christmas star! |
| Photo 2 cue | `xmas_photo2_3.mp3` | Picture two, coming up! Laugh big, pose bold, and let the magic do the rest! |
| Photo 3 cue | `xmas_photo3_1.mp3` | Last shot! Make it magical! Big smiles and a whole lot of Christmas spirit! |
| Photo 3 cue | `xmas_photo3_2.mp3` | Final picture! Shine brighter than the tree and strike your merriest pose! |
| Photo 3 cue | `xmas_photo3_3.mp3` | One last one! Don't be shy! Bring the holiday drama and your favorite pose! |
| Countdown | `xmas_countdown_1.mp3` | Three, two, one — Merry Christmas! |
| Countdown | `xmas_countdown_2.mp3` | In three, two, one — say Christmas! |
| Complete | `xmas_complete_1.mp3` | Sensational! Your Christmas keepsake is ready! |
| Complete | `xmas_complete_2.mp3` | Ho ho ho, picture perfect! Your holiday strip is ready to take home! |
| Complete | `xmas_complete_3.mp3` | Wonderful! Your Christmas photos are ready! Go make someone's day! |
| Cancelled | `xmas_cancelled_1.mp3` | Oops, that session wrapped up early. No worries, let's start again whenever you're ready! |
| Cancelled | `xmas_cancelled_2.mp3` | Session cancelled! But the holiday magic isn't going anywhere. Come back and try again! |

No line mentions PSSC.

## Regenerating

```powershell
$env:ELEVENLABS_API_KEY = "sk_..."   # never commit this
python tools/generate_voiceovers.py
python build_exe.py
```

Keep the filenames identical: `static/js/app.js` (`AUDIO_CATEGORIES`) and
`audio/voiceover_scripts.json` reference them directly. The countdown clips must
stay at or under ~3 seconds because the guide fires when the on-screen countdown
shows "3".
