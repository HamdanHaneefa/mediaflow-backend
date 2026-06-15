import sys
import os
from datetime import datetime, timedelta
from uuid import uuid4

# Adjust PYTHONPATH to discover app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal, engine, Base
from app.models.crm import Contact, Project, Task, AccountGroup, Transaction

def seed_db():
    print("Initializing database connection...")
    db = SessionLocal()
    try:
        # Create tables first if they don't exist
        print("Creating database tables...")
        Base.metadata.create_all(bind=engine)

        # Clear existing entries safely
        print("Clearing old crm data...")
        db.query(Transaction).delete()
        db.query(AccountGroup).delete()
        db.query(Task).delete()
        db.query(Project).delete()
        db.query(Contact).delete()
        db.commit()

        # 1. Create Mock Contacts
        print("Inserting contacts...")
        c1 = Contact(
            id=uuid4(),
            name="Alexander Wright",
            email="alexander@wrightmedia.co",
            phone="+1 (555) 234-5678",
            company="Wright Media Co.",
            role="Client",
            status="Active",
            notes="Primary client contact for corporate marketing campaign.",
            tags=["Enterprise", "VIP"]
        )
        c2 = Contact(
            id=uuid4(),
            name="Seraphina Rose",
            email="seraphina@creativebloom.io",
            phone="+1 (555) 345-6789",
            company="Creative Bloom",
            role="Client",
            status="Active",
            notes="Interested in scaling up documentary film production.",
            tags=["Creative", "Staging"]
        )
        c3 = Contact(
            id=uuid4(),
            name="Marcus Chen",
            email="marcus@vividcolor.com",
            phone="+1 (555) 456-7890",
            company="Vivid Color Grading",
            role="Freelancer",
            status="Active",
            notes="Expert post-production and color calibration contractor.",
            tags=["Technical", "Post-prod"]
        )
        c4 = Contact(
            id=uuid4(),
            name="Elena Rostova",
            email="elena@soundbridge.net",
            phone="+1 (555) 567-8901",
            company="SoundBridge Studios",
            role="Partner",
            status="Prospect",
            notes="Strategic audio mastering partner based in Europe.",
            tags=["Sound", "Partner"]
        )

        db.add_all([c1, c2, c3, c4])
        db.commit()

        # Refresh instances to get loaded state
        db.refresh(c1)
        db.refresh(c2)
        db.refresh(c3)
        db.refresh(c4)

        # 2. Create Mock Projects
        print("Inserting projects...")
        p1 = Project(
            id=uuid4(),
            title="Wright Media Branding Campaign",
            description="Complete social media rebranding, including 4K commercial videos and graphic content packages.",
            type="Social Media",
            status="Active",
            phase="Production",
            client_id=c1.id,
            budget=24500.00,
            start_date=datetime.now() - timedelta(days=10),
            end_date=datetime.now() + timedelta(days=30),
            team_members=[str(c3.id)]
        )

        p2 = Project(
            id=uuid4(),
            title="Creative Bloom Documentary Film",
            description="Feature-length brand documentary highlighting green sustainable manufacturing initiatives.",
            type="Documentary",
            status="Active",
            phase="Pre-production",
            client_id=c2.id,
            budget=48000.00,
            start_date=datetime.now() + timedelta(days=5),
            end_date=datetime.now() + timedelta(days=90),
            team_members=[str(c3.id), str(c4.id)]
        )

        db.add_all([p1, p2])
        db.commit()

        db.refresh(p1)
        db.refresh(p2)

        # 3. Create Mock Tasks
        print("Inserting tasks...")
        t1 = Task(
            id=uuid4(),
            title="Finalize Script & Storyboard",
            description="Complete final review of the commercial script with client feedback.",
            status="Completed",
            project_id=p1.id,
            assigned_to=c1.id,
            due_date=(datetime.now() - timedelta(days=2)).date(),
            priority="High",
            type="Creative"
        )

        t2 = Task(
            id=uuid4(),
            title="Primary Footage Color Grading",
            description="Apply color LUTs and resolve tone curves for initial branding cut.",
            status="In Progress",
            project_id=p1.id,
            assigned_to=c3.id,
            due_date=(datetime.now() + timedelta(days=4)).date(),
            priority="High",
            type="Technical"
        )

        t3 = Task(
            id=uuid4(),
            title="Location Scouting & Permits",
            description="Acquire municipality permits and book shooting spots for the documentary.",
            status="To Do",
            project_id=p2.id,
            assigned_to=c2.id,
            due_date=(datetime.now() + timedelta(days=7)).date(),
            priority="Medium",
            type="Administrative"
        )

        db.add_all([t1, t2, t3])
        db.commit()

        # 4. Create Account Groups
        print("Inserting account groups...")
        ag_income_fees = AccountGroup(id=uuid4(), name="Project Fees", type="Income", description="Standard billing for projects")
        ag_income_license = AccountGroup(id=uuid4(), name="Asset Licensing", type="Income", description="Licensing existing creative assets")
        ag_expense_software = AccountGroup(id=uuid4(), name="Software & SaaS", type="Expense", description="Cloud tools and subscriptions")
        ag_expense_freelance = AccountGroup(id=uuid4(), name="Freelancer Payments", type="Expense", description="External contractors")
        
        db.add_all([ag_income_fees, ag_income_license, ag_expense_software, ag_expense_freelance])
        db.commit()
        db.refresh(ag_income_fees)
        db.refresh(ag_expense_software)
        db.refresh(ag_expense_freelance)

        # 5. Create Transactions
        print("Inserting transactions...")
        tx1 = Transaction(
            id=uuid4(), type="INCOME", amount=12000.00, date=datetime.now().date(),
            description="Initial deposit", group_id=ag_income_fees.id, project_id=p1.id, contact_id=c1.id
        )
        tx2 = Transaction(
            id=uuid4(), type="EXPENSE", amount=150.00, date=datetime.now().date(),
            description="Adobe Creative Cloud", group_id=ag_expense_software.id
        )
        tx3 = Transaction(
            id=uuid4(), type="EXPENSE", amount=850.00, date=(datetime.now() - timedelta(days=1)).date(),
            description="Color grading contractor advance", group_id=ag_expense_freelance.id, project_id=p1.id, contact_id=c3.id
        )

        db.add_all([tx1, tx2, tx3])
        db.commit()

        print("Database seeded successfully with beautiful real records!")
    except Exception as error:
        print(f"Error seeding database: {error}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_db()
