# Task 10: Database Migrations & Search

**Epic:** Advanced Features
**Timeline:** Days 22-23
**Estimated Effort:** 16 hours

## Description
Create comprehensive Alembic migrations for all models, add performance indexes, and implement full-text search functionality using PostgreSQL's built-in search capabilities.

## Acceptance Criteria

### Day 22: Comprehensive Database Migrations
- [ ] Create comprehensive Alembic migrations for all models:
  - [ ] Initial schema migration with all tables
  - [ ] Add performance indexes for frequently queried fields
  - [ ] Add full-text search indexes using PostgreSQL GIN
  - [ ] Add foreign key constraints and relationships
  - [ ] Add check constraints for data validation
- [ ] Migration scripts for performance optimization:
  - [ ] Index on users.email and users.username
  - [ ] Index on tasks.status, tasks.priority, tasks.assignee_id
  - [ ] Index on tasks.project_id and tasks.creator_id
  - [ ] Index on projects.owner_id and projects.name
  - [ ] Index on activity_logs.user_id and activity_logs.timestamp
- [ ] Create migration utilities:
  - [ ] Data migration helpers
  - [ ] Index creation utilities
  - [ ] Migration rollback procedures

### Day 23: Full-Text Search Implementation
- [ ] Implement full-text search using PostgreSQL:
  - [ ] Create `ts_vector` column on tasks table
  - [ ] Add GIN index for full-text search
  - [ ] Create search ranking and highlighting
  - [ ] Implement search query parsing
- [ ] Create search service in `features/tasks/core/services.py`:
  - [ ] `search_tasks()` with relevance ranking
  - [ ] Search result highlighting
  - [ ] Search filters (status, priority, project)
  - [ ] Search pagination and sorting
- [ ] Add search endpoint:
  - [ ] `GET /api/v1/tasks/search?q=<query>`
  - [ ] Support for advanced search operators
  - [ ] Search result caching

## Technical Requirements

### Database Migration Structure
```python
# alembic/versions/007_add_performance_indexes.py
"""Add performance indexes

Revision ID: 007
Revises: 006
Create Date: 2024-01-01 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

def upgrade():
    # User table indexes
    op.create_index('ix_users_email', 'users', ['email'])
    op.create_index('ix_users_username', 'users', ['username'])
    op.create_index('ix_users_role', 'users', ['role'])
    op.create_index('ix_users_is_active', 'users', ['is_active'])

    # Task table indexes
    op.create_index('ix_tasks_status', 'tasks', ['status'])
    op.create_index('ix_tasks_priority', 'tasks', ['priority'])
    op.create_index('ix_tasks_assignee_id', 'tasks', ['assignee_id'])
    op.create_index('ix_tasks_creator_id', 'tasks', ['creator_id'])
    op.create_index('ix_tasks_project_id', 'tasks', ['project_id'])
    op.create_index('ix_tasks_due_date', 'tasks', ['due_date'])
    op.create_index('ix_tasks_created_at', 'tasks', ['created_at'])

    # Composite indexes for common queries
    op.create_index(
        'ix_tasks_assignee_status',
        'tasks',
        ['assignee_id', 'status']
    )
    op.create_index(
        'ix_tasks_project_status',
        'tasks',
        ['project_id', 'status']
    )

    # Project table indexes
    op.create_index('ix_projects_owner_id', 'projects', ['owner_id'])
    op.create_index('ix_projects_name', 'projects', ['name'])
    op.create_index('ix_projects_is_active', 'projects', ['is_active'])

    # Activity logs indexes
    op.create_index('ix_activity_logs_user_id', 'activity_logs', ['user_id'])
    op.create_index('ix_activity_logs_timestamp', 'activity_logs', ['timestamp'])
    op.create_index('ix_activity_logs_resource_type', 'activity_logs', ['resource_type'])

def downgrade():
    # Drop all indexes
    op.drop_index('ix_users_email')
    op.drop_index('ix_users_username')
    # ... (drop all other indexes)
```

### Full-Text Search Migration
```python
# alembic/versions/008_add_fulltext_search.py
"""Add full-text search capabilities

Revision ID: 008
Revises: 007
Create Date: 2024-01-01 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

def upgrade():
    # Add tsvector column for full-text search
    op.add_column(
        'tasks',
        sa.Column(
            'search_vector',
            postgresql.TSVECTOR(),
            nullable=True
        )
    )

    # Create GIN index for full-text search
    op.create_index(
        'ix_tasks_search_vector',
        'tasks',
        ['search_vector'],
        postgresql_using='gin'
    )

    # Create trigger to automatically update search_vector
    op.execute("""
        CREATE OR REPLACE FUNCTION update_task_search_vector()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.search_vector :=
                setweight(to_tsvector('english', COALESCE(NEW.title, '')), 'A') ||
                setweight(to_tsvector('english', COALESCE(NEW.description, '')), 'B');
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    op.execute("""
        CREATE TRIGGER update_task_search_vector_trigger
        BEFORE INSERT OR UPDATE ON tasks
        FOR EACH ROW EXECUTE FUNCTION update_task_search_vector();
    """)

    # Update existing records
    op.execute("""
        UPDATE tasks SET search_vector =
            setweight(to_tsvector('english', COALESCE(title, '')), 'A') ||
            setweight(to_tsvector('english', COALESCE(description, '')), 'B');
    """)

def downgrade():
    op.execute("DROP TRIGGER IF EXISTS update_task_search_vector_trigger ON tasks;")
    op.execute("DROP FUNCTION IF EXISTS update_task_search_vector();")
    op.drop_index('ix_tasks_search_vector')
    op.drop_column('tasks', 'search_vector')
```

### Full-Text Search Service
```python
# features/tasks/core/services.py (addition)
from sqlalchemy import func, text
from sqlalchemy.orm import Query

class TaskService:
    async def search_tasks(
        self,
        query: str,
        user: User,
        filters: TaskFilter = None,
        limit: int = 20,
        offset: int = 0
    ) -> PaginatedResponse[TaskSearchResult]:
        """
        Full-text search for tasks with ranking and highlighting
        """
        # Parse search query
        search_query = self._parse_search_query(query)

        # Base query with permissions
        base_query = self._get_user_tasks_query(user)

        # Add full-text search
        search_filter = func.to_tsquery('english', search_query)
        base_query = base_query.filter(
            Task.search_vector.op('@@')(search_filter)
        )

        # Add ranking
        rank = func.ts_rank(Task.search_vector, search_filter)
        base_query = base_query.add_columns(rank.label('rank'))

        # Add highlighting
        headline = func.ts_headline(
            'english',
            func.concat(Task.title, ' ', Task.description),
            search_filter,
            'MaxWords=35, MinWords=15, ShortWord=3, HighlightAll=FALSE'
        )
        base_query = base_query.add_columns(headline.label('highlight'))

        # Apply additional filters
        if filters:
            base_query = self._apply_search_filters(base_query, filters)

        # Order by relevance, then by date
        base_query = base_query.order_by(
            text('rank DESC'),
            Task.created_at.desc()
        )

        # Execute query with pagination
        total_query = base_query.statement.with_only_columns(
            func.count(Task.id)
        )
        total = await self.db.scalar(total_query)

        results = await self.db.execute(
            base_query.offset(offset).limit(limit)
        )

        # Process results
        search_results = []
        for row in results:
            task, rank, highlight = row
            search_results.append(
                TaskSearchResult(
                    **task.__dict__,
                    relevance_score=float(rank),
                    highlight=highlight
                )
            )

        return PaginatedResponse(
            items=search_results,
            total=total,
            limit=limit,
            offset=offset,
            has_next=offset + limit < total
        )

    def _parse_search_query(self, query: str) -> str:
        """
        Parse user search query into PostgreSQL tsquery format
        """
        # Handle quoted phrases
        import re

        # Replace quoted phrases with exact matches
        query = re.sub(r'"([^"]+)"', r"'\1'", query)

        # Split into words and join with &
        words = query.split()
        processed_words = []

        for word in words:
            if word.startswith("'") and word.endswith("'"):
                # Quoted phrase - keep as is
                processed_words.append(word)
            else:
                # Regular word - add prefix matching
                processed_words.append(f"{word}:*")

        return " & ".join(processed_words)
```

### Search API Endpoint
```python
# features/tasks/v1/routers.py (addition)
@router.get("/search", response_model=PaginatedResponse[TaskSearchResult])
async def search_tasks(
    q: str = Query(..., description="Search query"),
    status: Optional[TaskStatus] = Query(None),
    priority: Optional[TaskPriority] = Query(None),
    project_id: Optional[UUID] = Query(None),
    limit: int = Query(20, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_active_user),
    task_service: TaskService = Depends(get_task_service)
):
    """
    Full-text search for tasks

    Supports:
    - Simple text search: "fix bug"
    - Quoted phrases: "fix critical bug"
    - Multiple terms: "fix bug urgent"
    - Combined with filters: status, priority, project
    """
    filters = TaskFilter(
        status=status,
        priority=priority,
        project_id=project_id
    )

    return await task_service.search_tasks(
        query=q,
        user=current_user,
        filters=filters,
        limit=limit,
        offset=offset
    )
```

### Search Result Schema
```python
# features/tasks/core/schemas.py (addition)
class TaskSearchResult(TaskResponse):
    relevance_score: float = Field(..., description="Search relevance score")
    highlight: str = Field(..., description="Highlighted search snippet")

    class Config:
        schema_extra = {
            "example": {
                "id": "uuid",
                "title": "Fix critical bug in authentication",
                "description": "There's a bug in the login system...",
                "status": "todo",
                "priority": "high",
                "relevance_score": 0.8,
                "highlight": "Fix <b>critical</b> <b>bug</b> in authentication system..."
            }
        }
```

## Definition of Done
- [ ] All database migrations created and tested
- [ ] Performance indexes added to all relevant columns
- [ ] Full-text search functionality implemented
- [ ] Search API endpoint working with proper ranking
- [ ] Search result highlighting functional
- [ ] Migration rollback procedures tested
- [ ] Database performance improved with indexes
- [ ] Search query parsing handles various formats
- [ ] Unit tests for search functionality
- [ ] Integration tests for search API

## Files to Create
- `alembic/versions/007_add_performance_indexes.py`
- `alembic/versions/008_add_fulltext_search.py`
- `shared/utils/migration_helpers.py`
- `features/tasks/core/search_service.py`
- Updated `features/tasks/core/services.py`
- Updated `features/tasks/v1/routers.py`
- Updated `features/tasks/core/schemas.py`

## Testing
- [ ] Test all database migrations up and down
- [ ] Test performance with large datasets
- [ ] Test full-text search with various queries
- [ ] Test search ranking and relevance
- [ ] Test search highlighting
- [ ] Test search with filters
- [ ] Test search pagination
- [ ] Test search performance under load

## Performance Considerations
- [ ] Monitor query execution plans
- [ ] Optimize search query performance
- [ ] Cache frequent search results
- [ ] Index maintenance and statistics
- [ ] Search result pagination efficiency

## Search Features
- [ ] Simple text search
- [ ] Quoted phrase search
- [ ] Boolean operators (AND, OR, NOT)
- [ ] Prefix matching
- [ ] Search result ranking
- [ ] Search result highlighting
- [ ] Search with additional filters
- [ ] Search autocomplete suggestions

## Database Indexes Strategy
### Single Column Indexes
- Primary keys (automatic)
- Foreign keys for joins
- Frequently filtered columns
- Sorting columns

### Composite Indexes
- Common filter combinations
- Covering indexes for frequent queries
- Order-specific indexes

### Specialized Indexes
- GIN indexes for full-text search
- Partial indexes for filtered queries
- Expression indexes for computed values
