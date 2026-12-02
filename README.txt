SKY CREW – ENGLISH FLIGHT SCHOOL | Prototype 1
================================================

WHAT YOU NEED
A Windows, Mac or Linux computer with Python 3 already installed. No additional Python packages are needed. The host computer and pupils' iPads need to be on a network that permits communication between devices. Do not install anything on a school computer without permission.

TRY AT HOME FIRST
1. Extract the entire ZIP into a folder. Do not open index.html directly.
2. On Windows, double-click START_WINDOWS.bat. Alternatively open a terminal in the folder and run python server.py (or python3 server.py on Mac/Linux).
3. Keep the server window open. In your browser visit http://localhost:8000.
4. Choose Create teacher session. Note the six-digit room code.
5. Open two separate private browser windows (or separately opened tabs, not duplicates) at http://localhost:8000. Enter the room code and different test names. Join as pupils.
6. On the teacher page, choose Open whiteboard in new tab. Then start the mission. The teacher sees the first private command. Read it aloud to the named pupil. On the corresponding pupil tab select the matching button. That pupil receives the next private command and name.
7. For a quick test select two flight minutes. The final minute is a landing challenge. Try incorrect answers, pause, resume and reset.

IN THE CLASSROOM
The server window prints an address such as http://192.168.1.20:8000 (your address will differ). Open THAT address on all classroom devices, not localhost. Create a room on your private teacher screen. Open the whiteboard view separately and project only that view; do not project the teacher panel because it contains the answer. If the IWB is just a mirrored screen, use a separate teacher device or extended desktop. Pupils join the room with first names (or two or three first names for a shared iPad). Use a first name and initial for duplicates. No pupil account is required. Up to 30 player devices can join.
If devices cannot connect, ask school IT whether local device communication and TCP port 8000 are permitted. Do not bypass school security or expose this prototype to the internet. A school-approved HTTPS hosting setup is a separate next step if local networking is unsuitable. This prototype has no public website.

GAME RULES
The controls remain visible on each pupil screen; only the active pupil can answer. The answer itself is only sent to the previous pupil and teacher, never to the whiteboard. A correct answer gives 10 shared points, triggers an action and passes a new instruction to the answering pupil. An incorrect answer deducts 5% fuel by default and allows another attempt. Five consecutive correct answers restore 10% fuel, capped at 100%. At less than 20% the fuel gauge changes colour. Zero fuel ends the mission with an emergency landing message. Default mission: nine minutes for take-off and cruise, one minute for the three-step final landing challenge. A safe landing completes the mission. Turn selection favours pupils with the fewest successful turns.

CUSTOMISE
Select a level, duration and fuel penalty before starting. Fifteen built-in actions and three command phrasings per action are provided. Expand Customise command bank to edit labels, icons and commands or disable optional actions. Save your custom bank on that browser for later sessions. New physical actions require code changes. Names and scores are held in server memory, not written to a database; they disappear when the server closes. Custom vocabulary is stored locally in the teacher browser. Use only first names or classroom identifiers, not sensitive data. This local prototype uses unencrypted HTTP and room codes are not strong access controls.

LIMITATIONS
This is a functional multiplayer logic prototype, not a production service. Flight graphics are simple SVG transitions and cabin emoji scenes, rather than detailed animated passengers. No alarm audio or dedicated random emergency events yet. Joining is only permitted before starting. Reloading the same tab usually restores the session; if a pupil loses their session entirely, reset the mission or create a new room. The registered crew list is not a live network presence indicator. Tested the server through HTTP with 30 simulated players, private commands, scoring, fuel, fair turns, pause/resume, landing and reset. JavaScript syntax checked; actual browser test was blocked by the test environment's network policy. Physical iPads and school network have not been tested.
