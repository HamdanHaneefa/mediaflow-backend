from fastapi import APIRouter, Depends
from app.api.deps import get_current_user, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.core.database import get_db
from app.models.crm import Project, Contact
from app.schemas.crm import ProjectCreate, ProjectUpdate, ProjectResponse

router = APIRouter(dependencies=[Depends(get_current_user)])

@router.get("/", response_model=List[ProjectResponse])
def read_projects(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Retrieve all projects from the database synchronously."""
    projects = db.query(Project).offset(skip).limit(limit).all()
    return projects

@router.get("/{project_id}", response_model=ProjectResponse)
def read_project(project_id: UUID, db: Session = Depends(get_db)):
    """Retrieve a single project by its UUID."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with ID {project_id} not found"
        )
    return project

@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(project_in: ProjectCreate, db: Session = Depends(get_db)):
    """Create a new project record."""
    # Verify that the client exists if a client_id was specified
    if project_in.client_id:
        client = db.query(Contact).filter(Contact.id == project_in.client_id).first()
        if not client:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Client contact with ID {project_in.client_id} does not exist"
            )

    db_project = Project(
        title=project_in.title,
        description=project_in.description,
        type=project_in.type,
        status=project_in.status,
        phase=project_in.phase,
        client_id=project_in.client_id,
        budget=project_in.budget,
        start_date=project_in.start_date,
        end_date=project_in.end_date,
        team_members=project_in.team_members
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(project_id: UUID, project_in: ProjectUpdate, db: Session = Depends(get_db)):
    """Update an existing project record."""
    db_project = db.query(Project).filter(Project.id == project_id).first()
    if not db_project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with ID {project_id} not found"
        )

    # Verify client exists if it's being updated
    if project_in.client_id:
        client = db.query(Contact).filter(Contact.id == project_in.client_id).first()
        if not client:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Client contact with ID {project_in.client_id} does not exist"
            )

    update_data = project_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_project, field, value)

    db.commit()
    db.refresh(db_project)
    return db_project

@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: UUID, db: Session = Depends(get_db)):
    """Delete a project record."""
    db_project = db.query(Project).filter(Project.id == project_id).first()
    if not db_project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with ID {project_id} not found"
        )
    db.delete(db_project)
    db.commit()
    return None
