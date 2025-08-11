# Buildathon Team Manager - Replit Deployment

A complete team management system for hackathons with Discord integration, optimized for Replit deployment.

## 🚀 Quick Deploy to Replit

### Step 1: Create a New Replit

1. Go to [Replit](https://replit.com)
2. Click "Create Repl"
3. Choose "Import from GitHub" or upload the `replit-deploy` folder
4. Select Python as the template

### Step 2: Set Up Discord Application

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Create a new application
3. Go to OAuth2 > URL Generator:
   - Select scopes: `identify`, `email`
   - Add redirect URL: `https://YOUR-REPL-NAME.YOUR-USERNAME.repl.co/auth/discord/callback`
4. Copy your Client ID and Client Secret
5. Go to Bot section (optional for bot features):
   - Create a bot
   - Copy the bot token

### Step 3: Configure Environment Variables

In Replit, go to the Secrets tab (🔒) and add:

```
DISCORD_CLIENT_ID=your_discord_client_id
DISCORD_CLIENT_SECRET=your_discord_client_secret
SECRET_KEY=generate-a-random-secret-key
DISCORD_BOT_TOKEN=your_bot_token (optional)
```

### Step 4: Run the Application

1. Click the "Run" button in Replit
2. The app will automatically:
   - Install dependencies
   - Initialize the SQLite database
   - Start the FastAPI backend
   - Serve the frontend

### Step 5: Access Your App

Your app will be available at:
```
https://YOUR-REPL-NAME.YOUR-USERNAME.repl.co
```

## 📁 Project Structure

```
replit-deploy/
├── app/                    # Backend application
│   ├── __init__.py
│   ├── main.py            # FastAPI application
│   ├── models.py          # Database models
│   ├── schemas.py         # Pydantic schemas
│   ├── auth.py            # Discord OAuth logic
│   └── database.py        # Database configuration
├── static/                # Frontend files
│   ├── index.html         # Main page
│   ├── success.html       # OAuth callback page
│   └── app.js            # JavaScript application
├── main.py               # Replit entry point
├── requirements.txt      # Python dependencies
├── .replit              # Replit configuration
└── replit.nix          # Nix configuration

```

## 🎯 Features

- **Team Management**: Create and manage hackathon teams
- **Discord OAuth**: Secure authentication with Discord
- **Application System**: Apply to join teams
- **Real-time Stats**: View team and user statistics
- **Responsive UI**: Works on desktop and mobile
- **SQLite Database**: No external database needed

## 🔧 Customization

### Modify Team Limits
Edit `app/models.py`:
```python
max_members = Column(Integer, default=5)  # Change default team size
```

### Update UI Theme
Edit `static/index.html` and modify Tailwind classes

### Add Custom Fields
1. Update models in `app/models.py`
2. Update schemas in `app/schemas.py`
3. Run the app to update database

## 🐛 Troubleshooting

### Database Issues
If you encounter database errors:
1. Delete `buildathon.db` file
2. Restart the Repl
3. Database will be recreated automatically

### Discord OAuth Not Working
1. Verify redirect URI matches exactly:
   `https://YOUR-REPL-NAME.YOUR-USERNAME.repl.co/auth/discord/callback`
2. Check Client ID and Secret are correct
3. Ensure scopes include `identify` and `email`

### Port Issues
The app automatically uses port 8000. If there are conflicts:
1. Stop the Repl
2. Clear the console
3. Run again

## 📊 API Documentation

Once running, access the interactive API docs at:
```
https://YOUR-REPL-NAME.YOUR-USERNAME.repl.co/docs
```

## 🔐 Security Notes

- Change `SECRET_KEY` to a random string in production
- Keep Discord credentials secure using Replit Secrets
- SQLite database is stored locally in the Repl

## 🚦 API Endpoints

- `GET /` - Main application page
- `GET /auth/discord` - Start Discord OAuth
- `GET /api/teams` - List all teams
- `POST /api/teams` - Create new team
- `POST /api/applications` - Apply to team
- `GET /api/stats` - Get statistics

## 📝 License

MIT License - Feel free to use for your hackathon!

## 🆘 Support

For issues or questions:
1. Check the [API docs](https://YOUR-REPL-NAME.YOUR-USERNAME.repl.co/docs)
2. Review error messages in Replit console
3. Restart the Repl if needed

---

Built for Buildathon.ai Hackathon 🚀