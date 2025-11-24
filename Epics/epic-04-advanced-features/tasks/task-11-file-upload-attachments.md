# Task 11: File Upload for Attachments

**Epic:** Advanced Features
**Timeline:** Days 24-25
**Estimated Effort:** 16 hours

## Description
Implement secure file upload system for task attachments with validation, storage management, and cleanup procedures for orphaned files.

## Acceptance Criteria

### Day 24: File Storage System
- [ ] Create `shared/utils/file_storage.py`:
  - [ ] Local file storage implementation
  - [ ] Secure filename generation (UUID-based)
  - [ ] File validation (type, size, content)
  - [ ] Directory structure management
  - [ ] File metadata tracking
- [ ] Implement file validation system:
  - [ ] Allowed file extensions whitelist
  - [ ] File size limits (configurable)
  - [ ] MIME type validation
  - [ ] Malware scanning (basic)
  - [ ] Image file processing and thumbnails
- [ ] Create file storage configuration:
  - [ ] Environment-based storage paths
  - [ ] File size limits per user role
  - [ ] Storage quota management

### Day 25: Attachment API & Cleanup
- [ ] Add attachment endpoints:
  - [ ] `POST /api/v1/tasks/{id}/attachments` - Upload file
  - [ ] `GET /api/v1/tasks/{id}/attachments` - List attachments
  - [ ] `GET /api/v1/tasks/{id}/attachments/{file_id}` - Download file
  - [ ] `DELETE /api/v1/tasks/{id}/attachments/{file_id}` - Delete file
- [ ] Create attachment model and migration:
  - [ ] Attachment table with metadata
  - [ ] Relationship with tasks
  - [ ] File tracking and versioning
- [ ] Implement file cleanup system:
  - [ ] Cleanup for orphaned files
  - [ ] Automatic cleanup on task deletion
  - [ ] Scheduled cleanup background task
  - [ ] Storage usage monitoring

## Technical Requirements

### File Storage Service
```python
# shared/utils/file_storage.py
import os
import uuid
import hashlib
import mimetypes
from pathlib import Path
from typing import Optional, BinaryIO
from PIL import Image
import magic

class FileStorageService:
    def __init__(self):
        self.base_path = Path(settings.UPLOAD_PATH)
        self.max_file_size = settings.MAX_FILE_SIZE
        self.allowed_extensions = settings.ALLOWED_EXTENSIONS
        self.allowed_mime_types = settings.ALLOWED_MIME_TYPES

    async def save_file(
        self,
        file: BinaryIO,
        original_filename: str,
        user_id: str,
        task_id: str
    ) -> dict:
        """Save uploaded file with validation"""

        # Validate file
        await self._validate_file(file, original_filename)

        # Generate secure filename
        file_id = str(uuid.uuid4())
        file_extension = self._get_safe_extension(original_filename)
        secure_filename = f"{file_id}{file_extension}"

        # Create directory structure
        upload_dir = self.base_path / "tasks" / task_id
        upload_dir.mkdir(parents=True, exist_ok=True)

        file_path = upload_dir / secure_filename

        # Save file
        file_content = await file.read()
        with open(file_path, "wb") as f:
            f.write(file_content)

        # Generate file metadata
        file_hash = hashlib.sha256(file_content).hexdigest()
        file_size = len(file_content)
        mime_type = magic.from_buffer(file_content, mime=True)

        # Create thumbnail for images
        thumbnail_path = None
        if mime_type.startswith('image/'):
            thumbnail_path = await self._create_thumbnail(file_path)

        return {
            "file_id": file_id,
            "original_filename": original_filename,
            "secure_filename": secure_filename,
            "file_path": str(file_path),
            "file_size": file_size,
            "mime_type": mime_type,
            "file_hash": file_hash,
            "thumbnail_path": thumbnail_path
        }

    async def _validate_file(self, file: BinaryIO, filename: str):
        """Validate uploaded file"""
        # Check file extension
        extension = Path(filename).suffix.lower()
        if extension not in self.allowed_extensions:
            raise ValueError(f"File type {extension} not allowed")

        # Check file size
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Reset to beginning

        if file_size > self.max_file_size:
            raise ValueError(f"File size {file_size} exceeds limit")

        # Check MIME type
        file_content = await file.read(1024)  # Read first 1KB
        file.seek(0)  # Reset

        mime_type = magic.from_buffer(file_content, mime=True)
        if mime_type not in self.allowed_mime_types:
            raise ValueError(f"MIME type {mime_type} not allowed")

    async def _create_thumbnail(self, image_path: Path) -> Optional[str]:
        """Create thumbnail for image files"""
        try:
            with Image.open(image_path) as img:
                # Create thumbnail
                img.thumbnail((200, 200), Image.Resampling.LANCZOS)

                # Save thumbnail
                thumbnail_path = image_path.parent / f"thumb_{image_path.name}"
                img.save(thumbnail_path, optimize=True, quality=85)

                return str(thumbnail_path)
        except Exception:
            return None

    async def delete_file(self, file_path: str) -> bool:
        """Delete file and its thumbnail"""
        try:
            path = Path(file_path)
            if path.exists():
                path.unlink()

            # Delete thumbnail if exists
            thumbnail_path = path.parent / f"thumb_{path.name}"
            if thumbnail_path.exists():
                thumbnail_path.unlink()

            return True
        except Exception:
            return False
```

### Attachment Model
```python
# features/attachments/core/models.py
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from shared.database.base import Base
import uuid

class Attachment(Base):
    __tablename__ = "attachments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id = Column(UUID(as_uuid=True), ForeignKey("tasks.id"), nullable=False)
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    # File information
    original_filename = Column(String(255), nullable=False)
    secure_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=False)
    mime_type = Column(String(100), nullable=False)
    file_hash = Column(String(64), nullable=False)  # SHA256

    # Optional thumbnail for images
    thumbnail_path = Column(String(500), nullable=True)

    # Metadata
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Relationships
    task = relationship("Task", back_populates="attachments")
    uploader = relationship("User")
```

### Attachment API Endpoints
```python
# features/attachments/v1/routers.py
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from typing import List

router = APIRouter(prefix="/api/v1/tasks/{task_id}/attachments", tags=["attachments"])

@router.post("/", response_model=AttachmentResponse)
async def upload_attachment(
    task_id: UUID,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    attachment_service: AttachmentService = Depends(get_attachment_service)
):
    """Upload file attachment to task"""

    # Verify user can modify task
    task = await task_service.get_task_by_id(task_id, current_user)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Check permissions
    if not can_modify_task(current_user, task):
        raise HTTPException(status_code=403, detail="Permission denied")

    try:
        attachment = await attachment_service.create_attachment(
            task_id=task_id,
            file=file,
            user_id=current_user.id
        )
        return attachment
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[AttachmentResponse])
async def list_attachments(
    task_id: UUID,
    current_user: User = Depends(get_current_active_user),
    attachment_service: AttachmentService = Depends(get_attachment_service)
):
    """List all attachments for a task"""

    # Verify user can view task
    task = await task_service.get_task_by_id(task_id, current_user)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return await attachment_service.get_task_attachments(task_id)

@router.get("/{attachment_id}")
async def download_attachment(
    task_id: UUID,
    attachment_id: UUID,
    current_user: User = Depends(get_current_active_user),
    attachment_service: AttachmentService = Depends(get_attachment_service)
):
    """Download attachment file"""

    # Verify permissions
    attachment = await attachment_service.get_attachment(
        attachment_id, task_id, current_user
    )
    if not attachment:
        raise HTTPException(status_code=404, detail="Attachment not found")

    return FileResponse(
        path=attachment.file_path,
        filename=attachment.original_filename,
        media_type=attachment.mime_type
    )

@router.delete("/{attachment_id}")
async def delete_attachment(
    task_id: UUID,
    attachment_id: UUID,
    current_user: User = Depends(get_current_active_user),
    attachment_service: AttachmentService = Depends(get_attachment_service)
):
    """Delete attachment"""

    attachment = await attachment_service.get_attachment(
        attachment_id, task_id, current_user
    )
    if not attachment:
        raise HTTPException(status_code=404, detail="Attachment not found")

    # Check permissions (owner or admin)
    if (attachment.uploaded_by != current_user.id and
        current_user.role != "admin"):
        raise HTTPException(status_code=403, detail="Permission denied")

    await attachment_service.delete_attachment(attachment_id)
    return {"message": "Attachment deleted successfully"}
```

### File Cleanup Service
```python
# shared/services/file_cleanup_service.py
import os
from pathlib import Path
from datetime import datetime, timedelta
from sqlalchemy import select

class FileCleanupService:
    def __init__(self, db_session, file_storage):
        self.db = db_session
        self.storage = file_storage

    async def cleanup_orphaned_files(self) -> dict:
        """Remove files that exist on disk but not in database"""

        orphaned_files = []
        upload_path = Path(settings.UPLOAD_PATH)

        # Scan all files in upload directory
        for file_path in upload_path.rglob("*"):
            if file_path.is_file() and not file_path.name.startswith("thumb_"):
                # Check if file exists in database
                stmt = select(Attachment).where(
                    Attachment.file_path == str(file_path)
                )
                result = await self.db.execute(stmt)
                attachment = result.scalar_one_or_none()

                if not attachment:
                    orphaned_files.append(file_path)

        # Delete orphaned files
        deleted_count = 0
        for file_path in orphaned_files:
            try:
                if await self.storage.delete_file(str(file_path)):
                    deleted_count += 1
            except Exception as e:
                logger.error(f"Failed to delete orphaned file {file_path}: {e}")

        return {
            "total_orphaned": len(orphaned_files),
            "deleted_count": deleted_count
        }

    async def cleanup_old_temp_files(self, days: int = 1) -> int:
        """Remove temporary files older than specified days"""

        cutoff_date = datetime.now() - timedelta(days=days)
        temp_path = Path(settings.TEMP_PATH)
        deleted_count = 0

        for file_path in temp_path.rglob("*"):
            if file_path.is_file():
                file_mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                if file_mtime < cutoff_date:
                    try:
                        file_path.unlink()
                        deleted_count += 1
                    except Exception as e:
                        logger.error(f"Failed to delete temp file {file_path}: {e}")

        return deleted_count
```

### Configuration Settings
```python
# shared/config.py (additions)
class Settings(BaseSettings):
    # ... existing settings ...

    # File upload settings
    UPLOAD_PATH: str = "uploads"
    TEMP_PATH: str = "temp"
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    MAX_FILES_PER_TASK: int = 10

    ALLOWED_EXTENSIONS: set = {
        ".pdf", ".doc", ".docx", ".txt", ".md",
        ".jpg", ".jpeg", ".png", ".gif", ".webp",
        ".zip", ".tar", ".gz", ".csv", ".xlsx"
    }

    ALLOWED_MIME_TYPES: set = {
        "application/pdf",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "text/plain", "text/markdown",
        "image/jpeg", "image/png", "image/gif", "image/webp",
        "application/zip", "application/x-tar", "application/gzip",
        "text/csv", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    }
```

## Definition of Done
- [ ] File storage service implemented with validation
- [ ] Attachment model and migration created
- [ ] All attachment API endpoints working
- [ ] File upload with security validation
- [ ] File download with proper headers
- [ ] File deletion with cleanup
- [ ] Thumbnail generation for images
- [ ] Orphaned file cleanup system
- [ ] Storage quota management
- [ ] Unit tests for file operations
- [ ] Integration tests for attachment API

## Files to Create
- `shared/utils/file_storage.py`
- `shared/services/file_cleanup_service.py`
- `features/attachments/core/models.py`
- `features/attachments/core/schemas.py`
- `features/attachments/core/services.py`
- `features/attachments/v1/routers.py`
- `alembic/versions/009_create_attachments_table.py`

## Testing
- [ ] Test file upload with valid files
- [ ] Test file upload with invalid files
- [ ] Test file size limit enforcement
- [ ] Test MIME type validation
- [ ] Test file download functionality
- [ ] Test file deletion and cleanup
- [ ] Test thumbnail generation
- [ ] Test orphaned file cleanup
- [ ] Test storage quota limits
- [ ] Test concurrent file uploads

## Security Considerations
- [ ] Secure filename generation
- [ ] File type validation (extension + MIME)
- [ ] File size limits
- [ ] Path traversal prevention
- [ ] Malware scanning (basic)
- [ ] Access control for file operations
- [ ] Secure file serving
- [ ] Input sanitization

## File Storage Strategy
### Local Storage Structure
```
uploads/
├── tasks/
│   ├── {task_id}/
│   │   ├── {file_id}.pdf
│   │   ├── thumb_{file_id}.jpg
│   │   └── ...
│   └── ...
└── temp/
    ├── {temp_id}
    └── ...
```

### File Validation Layers
1. **Extension Check**: Whitelist of allowed extensions
2. **MIME Type Check**: Validate actual file content
3. **Size Check**: Enforce file size limits
4. **Content Scan**: Basic malware detection
5. **Image Processing**: Validate and process images

### Cleanup Strategies
- **Immediate**: Delete files when attachments are removed
- **Scheduled**: Daily cleanup of orphaned files
- **Temporary**: Hourly cleanup of temp files
- **Quota**: Enforce storage limits per user/project
