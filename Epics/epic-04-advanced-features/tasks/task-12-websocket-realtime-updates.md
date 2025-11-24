# Task 12: WebSocket Real-Time Updates

**Epic:** Advanced Features
**Timeline:** Days 26-28
**Estimated Effort:** 24 hours

## Description
Implement WebSocket connections for real-time updates, create connection management system, and establish broadcasting for task and project events with proper authentication.

## Acceptance Criteria

### Day 26: WebSocket Setup & Connection Management
- [ ] Set up WebSocket endpoint in `app/main.py`:
  - [ ] WebSocket route configuration
  - [ ] Connection handling and lifecycle
  - [ ] Error handling for WebSocket connections
  - [ ] Connection authentication and authorization
- [ ] Create `shared/websocket/manager.py`:
  - [ ] Connection manager for WebSocket clients
  - [ ] Room-based broadcasting (by project/user)
  - [ ] Connection state management
  - [ ] Message queuing for offline clients
- [ ] Implement WebSocket authentication:
  - [ ] JWT token validation for WebSocket connections
  - [ ] User identification and session management
  - [ ] Permission-based room access

### Day 27: Real-Time Event Broadcasting
- [ ] Implement WebSocket endpoint:
  - [ ] `WS /api/v1/ws/tasks` - real-time task updates
  - [ ] `WS /api/v1/ws/projects/{id}` - project-specific updates
  - [ ] `WS /api/v1/ws/notifications` - user notifications
- [ ] Broadcast events for task operations:
  - [ ] Task created/updated/deleted
  - [ ] Task assigned/unassigned
  - [ ] Task status changes
  - [ ] Task comments added (if implemented)
- [ ] Broadcast events for project operations:
  - [ ] Project created/updated/deleted
  - [ ] Project member added/removed
  - [ ] Project status changes

### Day 28: Event Integration & Testing Client
- [ ] Integrate WebSocket broadcasting with existing services:
  - [ ] Add broadcasting to task service methods
  - [ ] Add broadcasting to project service methods
  - [ ] Add broadcasting to user service methods
  - [ ] Queue events for background processing
- [ ] Create WebSocket event schemas:
  - [ ] Event type definitions
  - [ ] Event payload structures
  - [ ] Event metadata (timestamp, user, etc.)
- [ ] Create simple WebSocket test client:
  - [ ] HTML page for testing WebSocket connections
  - [ ] JavaScript client for event handling
  - [ ] Connection status and event logging

## Technical Requirements

### WebSocket Connection Manager
```python
# shared/websocket/manager.py
import json
import asyncio
from typing import Dict, List, Set, Optional
from fastapi import WebSocket, WebSocketDisconnect
from uuid import UUID
import logging

logger = logging.getLogger(__name__)

class ConnectionManager:
    def __init__(self):
        # Active connections by user_id
        self.active_connections: Dict[str, List[WebSocket]] = {}

        # Room subscriptions (project_id -> set of user_ids)
        self.room_subscriptions: Dict[str, Set[str]] = {}

        # User room memberships (user_id -> set of room_ids)
        self.user_rooms: Dict[str, Set[str]] = {}

        # Connection metadata
        self.connection_metadata: Dict[WebSocket, dict] = {}

    async def connect(self, websocket: WebSocket, user_id: str, user_data: dict):
        """Accept WebSocket connection and register user"""
        await websocket.accept()

        # Add connection to user's connection list
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)

        # Store connection metadata
        self.connection_metadata[websocket] = {
            "user_id": user_id,
            "user_data": user_data,
            "connected_at": datetime.utcnow()
        }

        logger.info(f"WebSocket connected for user {user_id}")

    def disconnect(self, websocket: WebSocket):
        """Remove WebSocket connection"""
        if websocket in self.connection_metadata:
            user_id = self.connection_metadata[websocket]["user_id"]

            # Remove from active connections
            if user_id in self.active_connections:
                self.active_connections[user_id].remove(websocket)
                if not self.active_connections[user_id]:
                    del self.active_connections[user_id]

            # Remove from room subscriptions
            if user_id in self.user_rooms:
                for room_id in self.user_rooms[user_id].copy():
                    self.leave_room(user_id, room_id)

            # Remove metadata
            del self.connection_metadata[websocket]

            logger.info(f"WebSocket disconnected for user {user_id}")

    def join_room(self, user_id: str, room_id: str):
        """Subscribe user to a room"""
        if room_id not in self.room_subscriptions:
            self.room_subscriptions[room_id] = set()
        self.room_subscriptions[room_id].add(user_id)

        if user_id not in self.user_rooms:
            self.user_rooms[user_id] = set()
        self.user_rooms[user_id].add(room_id)

        logger.debug(f"User {user_id} joined room {room_id}")

    def leave_room(self, user_id: str, room_id: str):
        """Unsubscribe user from a room"""
        if room_id in self.room_subscriptions:
            self.room_subscriptions[room_id].discard(user_id)
            if not self.room_subscriptions[room_id]:
                del self.room_subscriptions[room_id]

        if user_id in self.user_rooms:
            self.user_rooms[user_id].discard(room_id)
            if not self.user_rooms[user_id]:
                del self.user_rooms[user_id]

        logger.debug(f"User {user_id} left room {room_id}")

    async def send_personal_message(self, message: dict, user_id: str):
        """Send message to specific user"""
        if user_id in self.active_connections:
            message_str = json.dumps(message)
            disconnected = []

            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_text(message_str)
                except:
                    disconnected.append(connection)

            # Clean up disconnected connections
            for connection in disconnected:
                self.disconnect(connection)

    async def broadcast_to_room(self, message: dict, room_id: str):
        """Broadcast message to all users in a room"""
        if room_id in self.room_subscriptions:
            tasks = []
            for user_id in self.room_subscriptions[room_id]:
                tasks.append(self.send_personal_message(message, user_id))

            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)

    async def broadcast_to_all(self, message: dict):
        """Broadcast message to all connected users"""
        message_str = json.dumps(message)
        disconnected = []

        for user_connections in self.active_connections.values():
            for connection in user_connections:
                try:
                    await connection.send_text(message_str)
                except:
                    disconnected.append(connection)

        # Clean up disconnected connections
        for connection in disconnected:
            self.disconnect(connection)

    def get_room_users(self, room_id: str) -> Set[str]:
        """Get list of users in a room"""
        return self.room_subscriptions.get(room_id, set()).copy()

    def get_user_rooms(self, user_id: str) -> Set[str]:
        """Get list of rooms user is subscribed to"""
        return self.user_rooms.get(user_id, set()).copy()

# Global connection manager instance
connection_manager = ConnectionManager()
```

### WebSocket Endpoints
```python
# app/websocket.py
from fastapi import WebSocket, WebSocketDisconnect, Depends, HTTPException
from shared.websocket.manager import connection_manager
from shared.security.auth import verify_websocket_token
from features.auth.v1.dependencies import get_user_from_token

@app.websocket("/api/v1/ws/tasks")
async def websocket_tasks_endpoint(
    websocket: WebSocket,
    token: str = None
):
    """WebSocket endpoint for real-time task updates"""

    # Authenticate user
    try:
        user = await get_user_from_token(token) if token else None
        if not user:
            await websocket.close(code=4001, reason="Authentication required")
            return
    except Exception:
        await websocket.close(code=4001, reason="Invalid token")
        return

    # Connect user
    await connection_manager.connect(websocket, str(user.id), {
        "username": user.username,
        "role": user.role
    })

    # Subscribe to user's projects
    user_projects = await get_user_projects(user.id)
    for project in user_projects:
        connection_manager.join_room(str(user.id), f"project:{project.id}")

    # Subscribe to personal notifications
    connection_manager.join_room(str(user.id), f"user:{user.id}")

    try:
        while True:
            # Handle incoming messages (optional)
            data = await websocket.receive_text()
            message = json.loads(data)

            # Handle different message types
            if message.get("type") == "ping":
                await websocket.send_text(json.dumps({
                    "type": "pong",
                    "timestamp": datetime.utcnow().isoformat()
                }))
            elif message.get("type") == "join_room":
                room_id = message.get("room_id")
                if await can_join_room(user, room_id):
                    connection_manager.join_room(str(user.id), room_id)
            elif message.get("type") == "leave_room":
                room_id = message.get("room_id")
                connection_manager.leave_room(str(user.id), room_id)

    except WebSocketDisconnect:
        connection_manager.disconnect(websocket)
```

### Event Broadcasting Service
```python
# shared/services/websocket_service.py
from shared.websocket.manager import connection_manager
from datetime import datetime
from typing import Dict, Any, Optional

class WebSocketService:
    @staticmethod
    async def broadcast_task_event(
        event_type: str,
        task_data: dict,
        user_id: str,
        project_id: Optional[str] = None
    ):
        """Broadcast task-related events"""

        event = {
            "type": "task_event",
            "event": event_type,
            "data": task_data,
            "user_id": user_id,
            "timestamp": datetime.utcnow().isoformat()
        }

        # Broadcast to project room if task belongs to project
        if project_id:
            await connection_manager.broadcast_to_room(
                event, f"project:{project_id}"
            )

        # Also send to task assignee if different from creator
        if task_data.get("assignee_id") and task_data["assignee_id"] != user_id:
            await connection_manager.send_personal_message(
                event, task_data["assignee_id"]
            )

    @staticmethod
    async def broadcast_project_event(
        event_type: str,
        project_data: dict,
        user_id: str
    ):
        """Broadcast project-related events"""

        event = {
            "type": "project_event",
            "event": event_type,
            "data": project_data,
            "user_id": user_id,
            "timestamp": datetime.utcnow().isoformat()
        }

        # Broadcast to project room
        await connection_manager.broadcast_to_room(
            event, f"project:{project_data['id']}"
        )

    @staticmethod
    async def send_notification(
        user_id: str,
        notification_type: str,
        title: str,
        message: str,
        data: Optional[dict] = None
    ):
        """Send personal notification to user"""

        notification = {
            "type": "notification",
            "notification_type": notification_type,
            "title": title,
            "message": message,
            "data": data or {},
            "timestamp": datetime.utcnow().isoformat()
        }

        await connection_manager.send_personal_message(notification, user_id)
```

### Integration with Services
```python
# features/tasks/core/services.py (additions)
from shared.services.websocket_service import WebSocketService

class TaskService:
    async def create_task(self, task_data: TaskCreate, user: User) -> Task:
        # ... existing creation logic ...

        # Broadcast task creation event
        await WebSocketService.broadcast_task_event(
            event_type="task_created",
            task_data={
                "id": str(task.id),
                "title": task.title,
                "status": task.status,
                "priority": task.priority,
                "assignee_id": str(task.assignee_id) if task.assignee_id else None,
                "project_id": str(task.project_id) if task.project_id else None
            },
            user_id=str(user.id),
            project_id=str(task.project_id) if task.project_id else None
        )

        # Send notification to assignee
        if task.assignee_id and task.assignee_id != user.id:
            await WebSocketService.send_notification(
                user_id=str(task.assignee_id),
                notification_type="task_assigned",
                title="New Task Assigned",
                message=f"You have been assigned to task: {task.title}",
                data={"task_id": str(task.id)}
            )

        return task

    async def update_task(
        self,
        task_id: UUID,
        task_update: TaskUpdate,
        user: User
    ) -> Task:
        # ... existing update logic ...

        # Broadcast task update event
        await WebSocketService.broadcast_task_event(
            event_type="task_updated",
            task_data={
                "id": str(task.id),
                "title": task.title,
                "status": task.status,
                "priority": task.priority,
                "changes": task_update.dict(exclude_unset=True)
            },
            user_id=str(user.id),
            project_id=str(task.project_id) if task.project_id else None
        )

        return task
```

### WebSocket Test Client
```html
<!-- static/websocket_test.html -->
<!DOCTYPE html>
<html>
<head>
    <title>TaskFlow WebSocket Test</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .container { max-width: 800px; margin: 0 auto; }
        .log { background: #f5f5f5; padding: 10px; height: 400px; overflow-y: scroll; border: 1px solid #ddd; }
        .controls { margin: 20px 0; }
        input, button { padding: 8px; margin: 5px; }
        .connected { color: green; }
        .disconnected { color: red; }
    </style>
</head>
<body>
    <div class="container">
        <h1>TaskFlow WebSocket Test Client</h1>

        <div class="controls">
            <input type="text" id="token" placeholder="JWT Token" style="width: 300px;">
            <button onclick="connect()">Connect</button>
            <button onclick="disconnect()">Disconnect</button>
            <span id="status" class="disconnected">Disconnected</span>
        </div>

        <div class="controls">
            <input type="text" id="message" placeholder="Message to send">
            <button onclick="sendMessage()">Send</button>
            <button onclick="clearLog()">Clear Log</button>
        </div>

        <div id="log" class="log"></div>
    </div>

    <script>
        let ws = null;

        function connect() {
            const token = document.getElementById('token').value;
            if (!token) {
                alert('Please enter a JWT token');
                return;
            }

            const wsUrl = `ws://localhost:8000/api/v1/ws/tasks?token=${token}`;
            ws = new WebSocket(wsUrl);

            ws.onopen = function(event) {
                updateStatus('Connected', 'connected');
                log('Connected to WebSocket');

                // Send ping every 30 seconds
                setInterval(() => {
                    if (ws && ws.readyState === WebSocket.OPEN) {
                        ws.send(JSON.stringify({type: 'ping'}));
                    }
                }, 30000);
            };

            ws.onmessage = function(event) {
                const message = JSON.parse(event.data);
                log(`Received: ${JSON.stringify(message, null, 2)}`);
            };

            ws.onclose = function(event) {
                updateStatus('Disconnected', 'disconnected');
                log(`Connection closed: ${event.code} - ${event.reason}`);
            };

            ws.onerror = function(error) {
                log(`WebSocket error: ${error}`);
            };
        }

        function disconnect() {
            if (ws) {
                ws.close();
                ws = null;
            }
        }

        function sendMessage() {
            const message = document.getElementById('message').value;
            if (ws && ws.readyState === WebSocket.OPEN && message) {
                ws.send(message);
                log(`Sent: ${message}`);
                document.getElementById('message').value = '';
            }
        }

        function updateStatus(text, className) {
            const status = document.getElementById('status');
            status.textContent = text;
            status.className = className;
        }

        function log(message) {
            const logDiv = document.getElementById('log');
            const timestamp = new Date().toLocaleTimeString();
            logDiv.innerHTML += `<div>[${timestamp}] ${message}</div>`;
            logDiv.scrollTop = logDiv.scrollHeight;
        }

        function clearLog() {
            document.getElementById('log').innerHTML = '';
        }
    </script>
</body>
</html>
```

## Definition of Done
- [ ] WebSocket endpoints implemented and working
- [ ] Connection manager handling multiple connections
- [ ] Room-based broadcasting functional
- [ ] Authentication for WebSocket connections
- [ ] Real-time events for task operations
- [ ] Real-time events for project operations
- [ ] Personal notifications system
- [ ] Integration with existing services
- [ ] WebSocket test client created
- [ ] Error handling for connection failures
- [ ] Unit tests for WebSocket functionality
- [ ] Integration tests for real-time events

## Files to Create
- `shared/websocket/manager.py`
- `shared/websocket/__init__.py`
- `shared/services/websocket_service.py`
- `app/websocket.py`
- `static/websocket_test.html`
- Updated service files with WebSocket integration

## Testing
- [ ] Test WebSocket connection and authentication
- [ ] Test room subscription and broadcasting
- [ ] Test personal message delivery
- [ ] Test connection cleanup on disconnect
- [ ] Test event broadcasting for task operations
- [ ] Test event broadcasting for project operations
- [ ] Test notification delivery
- [ ] Test WebSocket under high load
- [ ] Test connection recovery and reconnection

## WebSocket Event Types
### Task Events
- `task_created`: New task created
- `task_updated`: Task modified
- `task_deleted`: Task removed
- `task_assigned`: Task assigned to user
- `task_status_changed`: Task status updated

### Project Events
- `project_created`: New project created
- `project_updated`: Project modified
- `project_deleted`: Project removed
- `project_member_added`: New member joined
- `project_member_removed`: Member left project

### Notification Events
- `notification`: Personal notification
- `system_announcement`: System-wide message
- `maintenance_notice`: Maintenance notification

## Performance Considerations
- [ ] Connection pooling and limits
- [ ] Message queuing for offline users
- [ ] Event batching for high-frequency updates
- [ ] Memory usage optimization
- [ ] Connection cleanup and garbage collection

## Security Considerations
- [ ] JWT token validation for WebSocket connections
- [ ] Room access control based on permissions
- [ ] Rate limiting for WebSocket messages
- [ ] Input validation for incoming messages
- [ ] Protection against WebSocket abuse
