from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class UserBase(BaseModel):
    username: str
    email: Optional[EmailStr] = None
    bio: Optional[str] = None
    skills: Optional[str] = None
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None

class UserCreate(UserBase):
    discord_id: str
    discriminator: Optional[str] = None
    avatar: Optional[str] = None

class UserUpdate(BaseModel):
    bio: Optional[str] = None
    skills: Optional[str] = None
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None

class User(UserBase):
    id: int
    discord_id: str
    avatar: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class TeamBase(BaseModel):
    name: str
    description: Optional[str] = None
    project_idea: Optional[str] = None
    tech_stack: Optional[str] = None
    max_members: int = 5
    is_open: bool = True

class TeamCreate(TeamBase):
    pass

class TeamUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    project_idea: Optional[str] = None
    tech_stack: Optional[str] = None
    max_members: Optional[int] = None
    is_open: Optional[bool] = None

class TeamMember(BaseModel):
    user_id: int
    username: str
    avatar: Optional[str] = None
    role: str
    joined_at: datetime

class Team(TeamBase):
    id: int
    owner_id: int
    owner: User
    current_member_count: int
    available_slots: int
    members: List[User]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class TeamList(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    tech_stack: Optional[str] = None
    is_open: bool
    current_member_count: int
    max_members: int
    available_slots: int
    owner: User
    
    class Config:
        from_attributes = True

class ApplicationBase(BaseModel):
    message: Optional[str] = None

class ApplicationCreate(ApplicationBase):
    team_id: int

class ApplicationReview(BaseModel):
    status: str  # accepted or rejected
    review_message: Optional[str] = None

class Application(ApplicationBase):
    id: int
    team_id: int
    applicant_id: int
    status: str
    applicant: User
    team: Team
    review_message: Optional[str] = None
    created_at: datetime
    reviewed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class NotificationBase(BaseModel):
    type: str
    content: str

class Notification(NotificationBase):
    id: int
    user_id: int
    is_read: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class TeamStats(BaseModel):
    total_teams: int
    open_teams: int
    total_users: int
    total_applications: int
    pending_applications: int