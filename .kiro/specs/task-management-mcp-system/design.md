# Design Document: Task Management MCP System

## Overview

The Task Management MCP System is a production-grade application that demonstrates best practices for building MCP servers with real-world functionality. The system consists of three main layers:

1. **MCP Server Layer**: FastMCP-based server that exposes task management capabilities as MCP tools and resources
2. **Business Logic Layer**: Core task management operations including CRUD operations, filtering, and statistics
3. **Persistence Layer**: SQLite database with proper schema management and transaction handling

The architecture follows separation of concerns, making it maintainable, testable, and suitable for production deployment. The system handles concurrent access, provides comprehensive error handling, and includes logging for operational monitoring.

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        AI Agent                              │
│                   (Strands/Claude/etc)                       │
└────────────────────────┬────────────────────────────────────┘
                         │ MCP Protocol
                         │ (stdio/HTTP)
┌────────────────────────▼────────────────────────────────────┐
│                    MCP Server Layer                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  FastMCP Server                                       │  │
│  │  - Tool Registration & Validation                     │  │
│  │  - Resource Exposure                                  │  │
│  │  - Request/Response Handling                          │  │
│  └──────────────────────┬───────────────────────────────┘  │
└─────────────────────────┼──────────────────────────────────┘
                          │
┌─────────────────────────▼──────────────────────────────────┐
│              Business Logic Layer                           │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  TaskManager                                          │  │
│  │  - create_task()                                      │  │
│  │  - update_task()                                      │  │
│  │  - get_task()                                         │  │
│  │  - list_tasks()                                       │  │
│  │  - delete_task()                                      │  │
│  │  - get_statistics()                                   │  │
│  └──────────────────────┬───────────────────────────────┘  │
└─────────────────────────┼──────────────────────────────────┘
                          │
┌─────────────────────────▼──────────────────────────────────┐
│               Persistence Layer                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  TaskRepository                                       │  │
│  │  - Database Connection Management                     │  │
│  │  - Schema Initialization                              │  │
│  │  - CRUD Operations with Transactions                  │  │
│  │  - Query Building & Filtering                         │  │
│  └──────────────────────┬───────────────────────────────┘  │
└─────────────────────────┼──────────────────────────────────┘
                          │
                   ┌──────▼──────┐
                   │   SQLite    │
                   │  Database   │
                   └─────────────┘
```

### Technology Stack

- **MCP Framework**: FastMCP (Python MCP server implementation)
- **Web Framework**: FastAPI (underlying framework for FastMCP)
- **Database**: SQLite with proper transaction handling
- **Data Validation**: Pydantic models for type safety
- **Logging**: Python logging module with structured output
- **Testing**: pytest for unit tests, Hypothesis for property-based testing

## Components and Interfaces

### 1. Data Models

#### Task Model
```python
class Task(BaseModel):
    id: str                          # UUID v4
    title: str                       # Required, 1-200 characters
    description: Optional[str]       # Optional, max 2000 characters
    status: TaskStatus              # Enum: pending, in_progress, completed
    priority: TaskPriority          # Enum: low, medium, high
    due_date: Optional[datetime]    # Optional ISO 8601 datetime
    created_at: datetime            # Auto-generated
    updated_at: datetime            # Auto-updated
    completed_at: Optional[datetime] # Set when status becomes completed
```

#### Enums
```python
class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"

class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
```

#### Statistics Model
```python
class TaskStatistics(BaseModel):
    total_tasks: int
    by_status: Dict[TaskStatus, int]
    by_priority: Dict[TaskPriority, int]
    completed_today: int
    overdue_tasks: int
```

### 2. MCP Server Layer

#### FastMCP Server Configuration
```python
mcp = FastMCP("Task Management System")
```

#### Exposed Tools

1. **create_task**
   - Input: title (str), description (Optional[str]), priority (Optional[str]), due_date (Optional[str])
   - Output: Task object
   - Description: Creates a new task with the provided details

2. **update_task**
   - Input: task_id (str), title (Optional[str]), description (Optional[str]), status (Optional[str]), priority (Optional[str]), due_date (Optional[str])
   - Output: Task object
   - Description: Updates an existing task with new values

3. **get_task**
   - Input: task_id (str)
   - Output: Task object
   - Description: Retrieves a specific task by ID

4. **list_tasks**
   - Input: status (Optional[str]), priority (Optional[str]), limit (Optional[int])
   - Output: List[Task]
   - Description: Lists tasks with optional filtering

5. **delete_task**
   - Input: task_id (str)
   - Output: Success message
   - Description: Deletes a task permanently

6. **get_statistics**
   - Input: None
   - Output: TaskStatistics object
   - Description: Returns aggregated statistics about tasks

#### Exposed Resources

1. **tasks://all**
   - Returns: JSON array of all tasks
   - Description: Read-only access to all tasks

2. **tasks://{task_id}**
   - Returns: JSON object of specific task
   - Description: Read-only access to individual task

### 3. Business Logic Layer

#### TaskManager Class

The TaskManager orchestrates business logic and coordinates between the MCP layer and persistence layer.

**Key Methods:**
- `create_task()`: Validates input, generates UUID, sets timestamps, delegates to repository
- `update_task()`: Validates updates, handles status transitions, updates timestamps
- `get_task()`: Retrieves task with error handling for not found
- `list_tasks()`: Applies filters and returns matching tasks
- `delete_task()`: Validates existence before deletion
- `get_statistics()`: Aggregates data from repository

**Responsibilities:**
- Input validation and sanitization
- Business rule enforcement (e.g., completed_at timestamp on status change)
- UUID generation
- Timestamp management
- Error handling and meaningful error messages

### 4. Persistence Layer

#### TaskRepository Class

The repository handles all database interactions with proper transaction management.

**Database Schema:**
```sql
CREATE TABLE tasks (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT,
    status TEXT NOT NULL,
    priority TEXT NOT NULL,
    due_date TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    completed_at TEXT
);

CREATE INDEX idx_status ON tasks(status);
CREATE INDEX idx_priority ON tasks(priority);
CREATE INDEX idx_created_at ON tasks(created_at);
```

**Key Methods:**
- `initialize_database()`: Creates schema if not exists
- `insert_task()`: Inserts new task with transaction
- `update_task()`: Updates task fields with transaction
- `get_task_by_id()`: Retrieves single task
- `get_all_tasks()`: Retrieves all tasks with optional filters
- `delete_task()`: Removes task with transaction
- `get_task_counts()`: Aggregates statistics

**Transaction Handling:**
- All write operations wrapped in transactions
- Automatic rollback on errors
- Connection pooling for concurrent access

## Data Models

### Database Design

The system uses a single normalized table with appropriate indexes for query performance. The schema supports:
- Fast lookups by ID (primary key)
- Efficient filtering by status and priority (indexed)
- Chronological ordering (created_at index)

### Data Flow

1. **Create Flow**: Agent → MCP Tool → TaskManager (validate, generate ID) → Repository (insert) → Database
2. **Read Flow**: Agent → MCP Resource/Tool → TaskManager → Repository (query) → Database → Return data
3. **Update Flow**: Agent → MCP Tool → TaskManager (validate, update timestamps) → Repository (update) → Database
4. **Delete Flow**: Agent → MCP Tool → TaskManager (validate exists) → Repository (delete) → Database

### Data Validation

- Pydantic models enforce type safety at API boundaries
- TaskManager validates business rules (e.g., title length, valid enum values)
- Repository validates data integrity before database operations
- MCP layer validates tool inputs against registered schemas


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Task creation generates unique identifiers
*For any* set of task creation requests with valid inputs, each created task should have a unique identifier that differs from all other task identifiers in the system.
**Validates: Requirements 1.1**

### Property 2: Task creation assigns default priority
*For any* task created without a priority specified, the task should have priority set to "medium".
**Validates: Requirements 1.2**

### Property 3: Task creation sets initial status
*For any* newly created task, the status should be "pending".
**Validates: Requirements 1.3**

### Property 4: Task creation persistence round-trip
*For any* valid task data, creating a task and then querying the database for that task ID should return a task with equivalent data.
**Validates: Requirements 1.4**

### Property 5: Task creation returns complete object
*For any* task creation request, the response should contain all task fields including id, title, description, status, priority, due_date, created_at, and updated_at.
**Validates: Requirements 1.5**

### Property 6: Partial updates preserve unmodified fields
*For any* existing task and any subset of updatable fields, updating only those fields should leave all other fields unchanged.
**Validates: Requirements 2.1**

### Property 7: Completion status sets timestamp
*For any* task updated to "completed" status, the task should have a non-null completed_at timestamp.
**Validates: Requirements 2.2**

### Property 8: Update non-existent task returns error
*For any* randomly generated task ID that doesn't exist in the database, attempting to update it should return an error indicating the task was not found.
**Validates: Requirements 2.3**

### Property 9: Task update persistence round-trip
*For any* existing task and valid update data, updating the task and then querying for it should return the task with the updated values.
**Validates: Requirements 2.4**

### Property 10: Updates modify timestamp
*For any* task update operation, the updated_at timestamp should be greater than or equal to the created_at timestamp.
**Validates: Requirements 2.5**

### Property 11: List without filters returns all tasks chronologically
*For any* set of tasks in the database, listing without filters should return all tasks ordered by created_at in ascending order.
**Validates: Requirements 3.1**

### Property 12: Status filter returns matching tasks only
*For any* status value and set of tasks, filtering by that status should return only tasks where the status field equals the filter value.
**Validates: Requirements 3.2**

### Property 13: Priority filter returns matching tasks only
*For any* priority value and set of tasks, filtering by that priority should return only tasks where the priority field equals the filter value.
**Validates: Requirements 3.3**

### Property 14: Combined filters apply all criteria
*For any* combination of status and priority filters, the results should contain only tasks that match both the status AND priority criteria.
**Validates: Requirements 3.4**

### Property 15: Task deletion removes from database
*For any* existing task, deleting it and then attempting to retrieve it should result in a "not found" error.
**Validates: Requirements 4.1**

### Property 16: Delete non-existent task returns error
*For any* randomly generated task ID that doesn't exist in the database, attempting to delete it should return an error indicating the task was not found.
**Validates: Requirements 4.2**

### Property 17: Deletion returns confirmation
*For any* successful task deletion, the response should contain a confirmation message.
**Validates: Requirements 4.3**

### Property 18: Deletion persists immediately
*For any* task deletion, immediately querying the database for that task ID should return no results.
**Validates: Requirements 4.4**

### Property 19: Statistics counts match actual tasks by status
*For any* set of tasks in the database, the statistics counts for each status should equal the actual number of tasks with that status.
**Validates: Requirements 5.1**

### Property 20: Statistics include all status categories
*For any* statistics response, it should contain counts for "pending", "in_progress", and "completed" statuses.
**Validates: Requirements 5.2**

### Property 21: Statistics total equals sum of status counts
*For any* statistics response, the total_tasks value should equal the sum of all status counts.
**Validates: Requirements 5.3**

### Property 22: Statistics counts match actual tasks by priority
*For any* set of tasks in the database, the statistics counts for each priority should equal the actual number of tasks with that priority.
**Validates: Requirements 5.4**

### Property 23: Invalid input produces descriptive errors
*For any* invalid input (empty title, invalid enum value, malformed date), the system should return an error message describing the validation failure.
**Validates: Requirements 6.2**

### Property 24: Failed operations maintain data integrity
*For any* operation that fails mid-execution, the database state should be identical to the state before the operation began (transaction rollback).
**Validates: Requirements 6.5**

### Property 25: System restart preserves all tasks
*For any* set of tasks created before a system restart, all tasks should be retrievable after the restart with identical data.
**Validates: Requirements 7.3**

### Property 26: Tasks resource returns all tasks
*For any* set of tasks in the database, requesting the tasks resource should return all tasks in valid JSON format.
**Validates: Requirements 8.1**

### Property 27: Individual task resource returns complete details
*For any* existing task ID, requesting the task resource for that ID should return the complete task object with all fields.
**Validates: Requirements 8.2**

### Property 28: Non-existent resource returns error
*For any* randomly generated task ID that doesn't exist, requesting the task resource should return an error indicating the resource was not found.
**Validates: Requirements 8.3**

### Property 29: Resource reads reflect current state
*For any* task that is updated, immediately reading the task resource should return the updated values.
**Validates: Requirements 8.4**

### Property 30: MCP responses follow protocol format
*For any* tool invocation, the response should conform to MCP protocol specifications with proper structure and content types.
**Validates: Requirements 10.3**

## Error Handling

### Error Categories

1. **Validation Errors**: Invalid input parameters (empty titles, invalid enums, malformed dates)
   - HTTP Status: 400 Bad Request
   - Response: Structured error with field-level details

2. **Not Found Errors**: Requested task doesn't exist
   - HTTP Status: 404 Not Found
   - Response: Error message with task ID

3. **Database Errors**: Connection failures, query errors, constraint violations
   - HTTP Status: 500 Internal Server Error
   - Response: Generic error message (details logged server-side)

4. **Protocol Errors**: MCP protocol violations
   - HTTP Status: 400 Bad Request
   - Response: MCP-formatted error

### Error Response Format

```python
{
    "error": {
        "code": "VALIDATION_ERROR",
        "message": "Invalid task data",
        "details": {
            "title": "Title cannot be empty",
            "priority": "Must be one of: low, medium, high"
        }
    }
}
```

### Transaction Rollback Strategy

- All write operations (create, update, delete) wrapped in database transactions
- On any error during operation, transaction automatically rolls back
- Database state remains consistent even if operation fails partway through
- Errors are logged with full context before rollback

### Retry Logic

- Database connection errors: Retry up to 3 times with exponential backoff
- Transient errors: Automatic retry with jitter
- Permanent errors: Fail immediately with appropriate error message

## Testing Strategy

### Unit Testing

The system will use pytest for unit testing with the following focus areas:

**TaskManager Tests:**
- Test each business logic method with valid inputs
- Test edge cases: empty strings, boundary values, null optionals
- Test error conditions: invalid IDs, invalid enum values
- Test timestamp generation and updates
- Test default value assignment

**TaskRepository Tests:**
- Test database initialization
- Test CRUD operations with in-memory SQLite
- Test transaction rollback on errors
- Test query filtering logic
- Test concurrent access scenarios

**MCP Server Tests:**
- Test tool registration and schema validation
- Test resource exposure and URI formatting
- Test request/response serialization
- Test error handling and error response format

### Property-Based Testing

The system will use Hypothesis (Python property-based testing library) to verify universal properties. Each property-based test will:

- Run a minimum of 100 iterations with randomly generated inputs
- Be tagged with a comment referencing the specific correctness property from this design document
- Use the format: `# Feature: task-management-mcp-system, Property {number}: {property_text}`

**Property Test Coverage:**

- **Properties 1-5**: Task creation behavior (unique IDs, defaults, persistence)
- **Properties 6-10**: Task update behavior (partial updates, timestamps, persistence)
- **Properties 11-14**: Task querying and filtering
- **Properties 15-18**: Task deletion
- **Properties 19-22**: Statistics calculation
- **Properties 23-24**: Error handling and data integrity
- **Properties 25**: Persistence across restarts
- **Properties 26-29**: Resource exposure
- **Property 30**: MCP protocol compliance

**Hypothesis Strategies:**

```python
# Generate random tasks
@st.composite
def task_data(draw):
    return {
        "title": draw(st.text(min_size=1, max_size=200)),
        "description": draw(st.one_of(st.none(), st.text(max_size=2000))),
        "priority": draw(st.sampled_from(["low", "medium", "high"])),
        "due_date": draw(st.one_of(st.none(), st.datetimes()))
    }

# Generate random filters
@st.composite
def task_filters(draw):
    return {
        "status": draw(st.one_of(st.none(), st.sampled_from(["pending", "in_progress", "completed"]))),
        "priority": draw(st.one_of(st.none(), st.sampled_from(["low", "medium", "high"])))
    }
```

### Integration Testing

- Test complete flows: create → update → query → delete
- Test MCP client connecting to server and invoking tools
- Test concurrent agent access scenarios
- Test system restart and data persistence
- Test error recovery and rollback scenarios

### Test Data Management

- Use in-memory SQLite for fast test execution
- Reset database state between tests
- Use fixtures for common test scenarios
- Generate realistic test data with Faker library

## Deployment Considerations

### Production Configuration

```python
# config.py
class Config:
    DATABASE_PATH = os.getenv("TASK_DB_PATH", "./data/tasks.db")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    MCP_SERVER_NAME = "Task Management System"
    MAX_TITLE_LENGTH = 200
    MAX_DESCRIPTION_LENGTH = 2000
```

### Logging Configuration

```python
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('task_mcp_server.log'),
        logging.StreamHandler()
    ]
)
```

### Database Location

- Development: `./data/tasks.db` (local file)
- Production: Configurable via environment variable
- Ensure directory exists and has write permissions
- Consider backup strategy for production data

### Running the Server

```bash
# Development
python task_mcp_server.py

# Production with custom config
export TASK_DB_PATH=/var/lib/task-mcp/tasks.db
export LOG_LEVEL=INFO
python task_mcp_server.py
```

### Monitoring and Health Checks

- Log all tool invocations with execution time
- Log all errors with full stack traces
- Expose health check endpoint for monitoring systems
- Track database connection pool status
- Monitor database file size growth

### Security Considerations

- Input validation on all tool parameters
- SQL injection prevention via parameterized queries
- No sensitive data in logs
- Rate limiting for production deployment (future enhancement)
- Authentication/authorization (future enhancement for multi-user scenarios)

## Future Enhancements

1. **Task Dependencies**: Support for task relationships and dependencies
2. **Task Tags**: Flexible categorization with tags
3. **Search**: Full-text search across task titles and descriptions
4. **Notifications**: Webhook or event-based notifications for task changes
5. **Multi-user Support**: User authentication and task ownership
6. **Task History**: Audit trail of all task changes
7. **Recurring Tasks**: Support for repeating tasks
8. **Attachments**: File attachments for tasks
9. **Comments**: Discussion threads on tasks
10. **API Rate Limiting**: Protection against abuse in production
