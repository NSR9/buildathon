from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import timedelta
import os

from app import models, schemas, auth
from app.database import engine, get_db
from app.auth import get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES, DISCORD_REDIRECT_URI

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Buildathon Team Manager", version="1.0.0")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Dynamic CORS for Replit
REPL_SLUG = os.getenv("REPL_SLUG", "")
REPL_OWNER = os.getenv("REPL_OWNER", "")
allowed_origins = ["http://localhost:3000", "http://localhost:5173"]
if REPL_SLUG and REPL_OWNER:
    allowed_origins.append(f"https://{REPL_SLUG}.{REPL_OWNER}.repl.co")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return FileResponse("static/index.html")

@app.get("/auth/success")
def auth_success():
    return FileResponse("static/success.html")

@app.get("/api")
def api_root():
    return {"message": "Buildathon Team Manager API", "version": "1.0.0"}

@app.get("/auth/discord")
def discord_login():
    discord_auth_url = f"https://discord.com/api/oauth2/authorize?client_id={auth.DISCORD_CLIENT_ID}&redirect_uri={DISCORD_REDIRECT_URI}&response_type=code&scope=identify%20email"
    return RedirectResponse(url=discord_auth_url)

@app.get("/auth/discord/callback")
async def discord_callback(code: str, db: Session = Depends(get_db)):
    try:
        token_data = await auth.exchange_code_for_token(code)
        discord_user = await auth.get_discord_user(token_data["access_token"])
        
        user = auth.get_or_create_user(db, discord_user)
        
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = auth.create_access_token(
            data={"sub": str(user.id)}, expires_delta=access_token_expires
        )
        
        # For Replit, redirect to the same domain
        if REPL_SLUG and REPL_OWNER:
            frontend_url = f"https://{REPL_SLUG}.{REPL_OWNER}.repl.co"
        else:
            frontend_url = os.getenv("FRONTEND_URL", "http://localhost:3000")
        
        return RedirectResponse(url=f"{frontend_url}/auth/success?token={access_token}")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/me", response_model=schemas.User)
async def get_current_user_info(current_user: models.User = Depends(get_current_user)):
    return current_user

@app.put("/api/me", response_model=schemas.User)
async def update_current_user(
    user_update: schemas.UserUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    for field, value in user_update.dict(exclude_unset=True).items():
        setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return current_user

@app.get("/api/stats", response_model=schemas.TeamStats)
def get_stats(db: Session = Depends(get_db)):
    total_teams = db.query(models.Team).count()
    open_teams = db.query(models.Team).filter(models.Team.is_open == True).count()
    total_users = db.query(models.User).count()
    total_applications = db.query(models.Application).count()
    pending_applications = db.query(models.Application).filter(
        models.Application.status == "pending"
    ).count()
    
    return schemas.TeamStats(
        total_teams=total_teams,
        open_teams=open_teams,
        total_users=total_users,
        total_applications=total_applications,
        pending_applications=pending_applications
    )

@app.get("/api/teams", response_model=List[schemas.TeamList])
def get_teams(
    skip: int = 0,
    limit: int = 100,
    open_only: bool = False,
    db: Session = Depends(get_db)
):
    query = db.query(models.Team)
    if open_only:
        query = query.filter(models.Team.is_open == True)
    teams = query.offset(skip).limit(limit).all()
    
    team_list = []
    for team in teams:
        team_dict = {
            "id": team.id,
            "name": team.name,
            "description": team.description,
            "tech_stack": team.tech_stack,
            "is_open": team.is_open,
            "current_member_count": team.current_member_count,
            "max_members": team.max_members,
            "available_slots": team.available_slots,
            "owner": team.owner
        }
        team_list.append(schemas.TeamList(**team_dict))
    
    return team_list

@app.get("/api/teams/{team_id}", response_model=schemas.Team)
def get_team(team_id: int, db: Session = Depends(get_db)):
    team = db.query(models.Team).filter(models.Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return team

@app.post("/api/teams", response_model=schemas.Team)
def create_team(
    team: schemas.TeamCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    existing_team = db.query(models.Team).filter(models.Team.name == team.name).first()
    if existing_team:
        raise HTTPException(status_code=400, detail="Team name already exists")
    
    db_team = models.Team(**team.dict(), owner_id=current_user.id)
    db_team.members.append(current_user)
    db.add(db_team)
    db.commit()
    db.refresh(db_team)
    return db_team

@app.put("/api/teams/{team_id}", response_model=schemas.Team)
def update_team(
    team_id: int,
    team_update: schemas.TeamUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    team = db.query(models.Team).filter(models.Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    
    if team.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only team owner can update team")
    
    for field, value in team_update.dict(exclude_unset=True).items():
        setattr(team, field, value)
    
    db.commit()
    db.refresh(team)
    return team

@app.delete("/api/teams/{team_id}")
def delete_team(
    team_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    team = db.query(models.Team).filter(models.Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    
    if team.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only team owner can delete team")
    
    db.delete(team)
    db.commit()
    return {"message": "Team deleted successfully"}

@app.post("/api/teams/{team_id}/leave")
def leave_team(
    team_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    team = db.query(models.Team).filter(models.Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    
    if current_user not in team.members:
        raise HTTPException(status_code=400, detail="You are not a member of this team")
    
    if team.owner_id == current_user.id:
        raise HTTPException(status_code=400, detail="Team owner cannot leave the team. Delete the team instead.")
    
    team.members.remove(current_user)
    db.commit()
    return {"message": "Successfully left the team"}

@app.post("/api/applications", response_model=schemas.Application)
def create_application(
    application: schemas.ApplicationCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    team = db.query(models.Team).filter(models.Team.id == application.team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    
    if not team.is_open:
        raise HTTPException(status_code=400, detail="Team is not accepting applications")
    
    if team.available_slots <= 0:
        raise HTTPException(status_code=400, detail="Team is full")
    
    if current_user in team.members:
        raise HTTPException(status_code=400, detail="You are already a member of this team")
    
    existing_application = db.query(models.Application).filter(
        models.Application.team_id == application.team_id,
        models.Application.applicant_id == current_user.id,
        models.Application.status == "pending"
    ).first()
    
    if existing_application:
        raise HTTPException(status_code=400, detail="You already have a pending application for this team")
    
    db_application = models.Application(
        **application.dict(),
        applicant_id=current_user.id
    )
    db.add(db_application)
    db.commit()
    db.refresh(db_application)
    
    notification = models.Notification(
        user_id=team.owner_id,
        type="application_received",
        content=f"{current_user.username} has applied to join {team.name}"
    )
    db.add(notification)
    db.commit()
    
    return db_application

@app.get("/api/applications", response_model=List[schemas.Application])
def get_applications(
    team_id: Optional[int] = None,
    status: Optional[str] = None,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(models.Application)
    
    if team_id:
        team = db.query(models.Team).filter(models.Team.id == team_id).first()
        if not team:
            raise HTTPException(status_code=404, detail="Team not found")
        
        if team.owner_id != current_user.id and current_user not in team.members:
            query = query.filter(models.Application.applicant_id == current_user.id)
        
        query = query.filter(models.Application.team_id == team_id)
    else:
        query = query.filter(models.Application.applicant_id == current_user.id)
    
    if status:
        query = query.filter(models.Application.status == status)
    
    return query.all()

@app.put("/api/applications/{application_id}/review", response_model=schemas.Application)
def review_application(
    application_id: int,
    review: schemas.ApplicationReview,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    application = db.query(models.Application).filter(
        models.Application.id == application_id
    ).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    team = application.team
    if team.owner_id != current_user.id and current_user not in team.members:
        raise HTTPException(status_code=403, detail="Only team members can review applications")
    
    if application.status != "pending":
        raise HTTPException(status_code=400, detail="Application has already been reviewed")
    
    application.status = review.status
    application.review_message = review.review_message
    application.reviewed_by = current_user.id
    application.reviewed_at = models.datetime.utcnow()
    
    if review.status == "accepted":
        if team.available_slots <= 0:
            raise HTTPException(status_code=400, detail="Team is full")
        
        team.members.append(application.applicant)
        
        notification = models.Notification(
            user_id=application.applicant_id,
            type="application_accepted",
            content=f"Your application to join {team.name} has been accepted!"
        )
        db.add(notification)
    else:
        notification = models.Notification(
            user_id=application.applicant_id,
            type="application_rejected",
            content=f"Your application to join {team.name} has been rejected."
        )
        db.add(notification)
    
    db.commit()
    db.refresh(application)
    return application

@app.get("/api/notifications", response_model=List[schemas.Notification])
def get_notifications(
    unread_only: bool = False,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(models.Notification).filter(
        models.Notification.user_id == current_user.id
    )
    
    if unread_only:
        query = query.filter(models.Notification.is_read == False)
    
    return query.order_by(models.Notification.created_at.desc()).limit(50).all()

@app.put("/api/notifications/{notification_id}/read")
def mark_notification_read(
    notification_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    notification = db.query(models.Notification).filter(
        models.Notification.id == notification_id,
        models.Notification.user_id == current_user.id
    ).first()
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    notification.is_read = True
    db.commit()
    return {"message": "Notification marked as read"}

@app.put("/api/notifications/read-all")
def mark_all_notifications_read(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db.query(models.Notification).filter(
        models.Notification.user_id == current_user.id,
        models.Notification.is_read == False
    ).update({"is_read": True})
    db.commit()
    return {"message": "All notifications marked as read"}