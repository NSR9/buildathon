from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Table
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

team_members = Table(
    'team_members',
    Base.metadata,
    Column('team_id', Integer, ForeignKey('teams.id')),
    Column('user_id', Integer, ForeignKey('users.id')),
    Column('role', String(50), default='member'),
    Column('joined_at', DateTime, default=datetime.utcnow)
)

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    discord_id = Column(String(100), unique=True, nullable=False)
    username = Column(String(100), nullable=False)
    discriminator = Column(String(10))
    avatar = Column(String(200))
    email = Column(String(100))
    bio = Column(Text)
    skills = Column(Text)
    github_url = Column(String(200))
    linkedin_url = Column(String(200))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    teams = relationship('Team', secondary=team_members, back_populates='members')
    owned_teams = relationship('Team', back_populates='owner')
    applications = relationship('Application', back_populates='applicant')

class Team(Base):
    __tablename__ = 'teams'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text)
    project_idea = Column(Text)
    tech_stack = Column(Text)
    max_members = Column(Integer, default=5)
    is_open = Column(Boolean, default=True)
    discord_channel_id = Column(String(100))
    owner_id = Column(Integer, ForeignKey('users.id'))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    owner = relationship('User', back_populates='owned_teams')
    members = relationship('User', secondary=team_members, back_populates='teams')
    applications = relationship('Application', back_populates='team')
    
    @property
    def current_member_count(self):
        return len(self.members)
    
    @property
    def available_slots(self):
        return self.max_members - self.current_member_count

class Application(Base):
    __tablename__ = 'applications'
    
    id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey('teams.id'))
    applicant_id = Column(Integer, ForeignKey('users.id'))
    message = Column(Text)
    status = Column(String(20), default='pending')  # pending, accepted, rejected
    reviewed_by = Column(Integer, ForeignKey('users.id'), nullable=True)
    review_message = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    reviewed_at = Column(DateTime, nullable=True)
    
    team = relationship('Team', back_populates='applications')
    applicant = relationship('User', back_populates='applications', foreign_keys=[applicant_id])
    reviewer = relationship('User', foreign_keys=[reviewed_by])

class Notification(Base):
    __tablename__ = 'notifications'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    type = Column(String(50))  # application_received, application_accepted, application_rejected, team_invite
    content = Column(Text)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship('User')