# Bay Schools Football League

A browser-only React + TypeScript prototype for the Bay Schools Football League.

## Requirements
- Node.js 20 or newer
- Visual Studio Code

## Run in VS Code
1. Extract the ZIP file.
2. Open the `bay-schools-football` folder in VS Code (`File` → `Open Folder`).
3. Open the integrated terminal (`Terminal` → `New Terminal`).
4. Run:

   ```bash
   npm install
   ```

5. Start the development server:

   ```bash
   npm run dev
   ```

6. Open the local address printed in the terminal (usually `http://localhost:5173`).

## Prototype sign-in
Open **Log in** and use either shortcut:
- **Log in as Representative** — submit scores, open disputes, report issues and read messages.
- **Log in as Admin** — manage schools, representatives, fixtures, results, disputes and reports.

The email/password form is a visual prototype; the role shortcut buttons are the demo sign-in.

## Notes
- No backend, API, database, localStorage, email, SMS or WhatsApp is used.
- State is shared between the public, representative and admin views while the page is open.
- Refreshing the browser resets all changes to the sample data.
- Fixture generation creates draft round-robin fixtures, including byes for odd team counts.
- This is prototype data, not a live league system.
