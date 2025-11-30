# Implementation Plan

- [ ] 1. Set up project structure and dependencies

  - Create directory structure: `mcp_project/` with subdirectories for `models/`, `repositories/`, `managers/`, and root files
  - Create `requirements.txt` with dependencies: fastmcp, pydantic, pytest, hypothesis
  - Create `config.py` module for environment variables (DATABASE_PATH, LOG_LEVEL, etc.)
  - Create `__init__.py` files for proper package structure
  - _Requirements: All_

- [ ] 2. Implement data models and enums
  - [ ] 2.1 Create Task, TaskStatus, and TaskPriority models in `mcp_project/models/task.py`
    - Define TaskStatus enum (pending, in_progress, completed)
    - Define TaskPriority enum (low, medium, high)
    - Define Task Pydantic model with all fields: id, title, description, status, priority, due_date, created_at, updated_at, completed_at
    - Add field validators for title length (1-200 chars) and description length (max 2000 chars)
    - Define TaskStatistics model for aggregated data
    - _Requirements: 1.1, 1.2, 1.3, 5.1, 5.2, 5.3, 5.4_
  
  - [ ] 2.2 Write property test for default values in `tests/test_models.py`
    - **Property 2: Task creation assigns default priority**
    - **Property 3: Task creation sets initial status**
    - **Validates: Requirements 1.2, 1.3**

- [ ] 3. Implement persistence layer (TaskRepository)
  - [ ] 3.1 Create TaskRepository class in `mcp_project/repositories/task_repository.py`
    - Implement `__init__` with database path parameter
    - Create `initialize_database()` method that creates tasks table with proper schema
    - Add indexes for status, priority, and created_at columns
    - Implement connection context manager for safe resource handling
    - _Requirements: 7.1_
  
  - [ ] 3.2 Implement CRUD operations with transactions
    - Write `insert_task(task: Task)` method with transaction handling
    - Write `update_task(task_id: str, updates: dict)` method with transaction handling
    - Write `get_task_by_id(task_id: str)` method returning Optional[Task]
    - Write `get_all_tasks(status: Optional[str], priority: Optional[str])` method with filtering
    - Write `delete_task(task_id: str)` method with transaction handling
    - _Requirements: 1.4, 2.4, 3.1, 3.2, 3.3, 3.4, 4.1, 4.4_
  
  - [ ] 3.3 Implement statistics aggregation methods
    - Write `get_task_counts()` method returning dict with status counts
    - Write `get_priority_counts()` method returning dict with priority counts
    - Write `get_total_count()` method returning total task count
    - _Requirements: 5.1, 5.2, 5.3, 5.4_
  
  - [ ] 3.4 Write property tests for persistence operations in `tests/test_repository.py`
    - **Property 4: Task creation persistence round-trip**
    - **Property 9: Task update persistence round-trip**
    - **Property 18: Deletion persists immediately**
    - **Property 25: System restart preserves all tasks**
    - **Validates: Requirements 1.4, 2.4, 4.4, 7.3**
  
  - [ ] 3.5 Write property test for transaction rollback in `tests/test_repository.py`
    - **Property 24: Failed operations maintain data integrity**
    - **Validates: Requirements 6.5**

- [ ] 4. Implement business logic layer (TaskManager)
  - [ ] 4.1 Create TaskManager class in `mcp_project/managers/task_manager.py`
    - Implement `__init__` accepting TaskRepository instance
    - Write `create_task(title, description, priority, due_date)` method with UUID generation
    - Add input validation and sanitization
    - Implement default value assignment (priority="medium", status="pending")
    - Add timestamp generation (created_at, updated_at)
    - _Requirements: 1.1, 1.2, 1.3, 1.5_
  
  - [ ] 4.2 Implement task update logic in TaskManager
    - Write `update_task(task_id, **updates)` method with partial update support
    - Implement status transition handling (set completed_at when status becomes "completed")
    - Add updated_at timestamp management
    - Implement validation for update fields
    - Raise TaskNotFoundError for non-existent tasks
    - _Requirements: 2.1, 2.2, 2.5_
  
  - [ ] 4.3 Implement task query operations in TaskManager
    - Write `get_task(task_id)` method with error handling (raise TaskNotFoundError if not found)
    - Write `list_tasks(status, priority)` method with filter support
    - Implement filter combination logic
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_
  
  - [ ] 4.4 Implement task deletion and statistics in TaskManager
    - Write `delete_task(task_id)` method with existence validation
    - Write `get_statistics()` method that aggregates data from repository
    - Return TaskStatistics object with all counts
    - _Requirements: 4.1, 4.2, 4.3, 5.1, 5.2, 5.3, 5.4, 5.5_
  
  - [ ] 4.5 Write property tests for business logic in `tests/test_manager.py`
    - **Property 1: Task creation generates unique identifiers**
    - **Property 5: Task creation returns complete object**
    - **Property 6: Partial updates preserve unmodified fields**
    - **Property 7: Completion status sets timestamp**
    - **Property 10: Updates modify timestamp**
    - **Validates: Requirements 1.1, 1.5, 2.1, 2.2, 2.5**
  
  - [ ] 4.6 Write property tests for query operations in `tests/test_manager.py`
    - **Property 11: List without filters returns all tasks chronologically**
    - **Property 12: Status filter returns matching tasks only**
    - **Property 13: Priority filter returns matching tasks only**
    - **Property 14: Combined filters apply all criteria**
    - **Validates: Requirements 3.1, 3.2, 3.3, 3.4**
  
  - [ ] 4.7 Write property tests for deletion in `tests/test_manager.py`
    - **Property 15: Task deletion removes from database**
    - **Property 17: Deletion returns confirmation**
    - **Validates: Requirements 4.1, 4.3**
  
  - [ ] 4.8 Write property tests for statistics in `tests/test_manager.py`
    - **Property 19: Statistics counts match actual tasks by status**
    - **Property 20: Statistics include all status categories**
    - **Property 21: Statistics total equals sum of status counts**
    - **Property 22: Statistics counts match actual tasks by priority**
    - **Validates: Requirements 5.1, 5.2, 5.3, 5.4**

- [ ] 5. Implement error handling
  - [ ] 5.1 Create custom exception classes in `mcp_project/exceptions.py`
    - Implement TaskNotFoundError exception
    - Implement ValidationError exception
    - Implement DatabaseError exception
    - Add descriptive error messages for each exception type
    - _Requirements: 6.2_
  
  - [ ] 5.2 Add error handling in TaskManager methods
    - Raise TaskNotFoundError in get_task, update_task, and delete_task when task doesn't exist
    - Raise ValidationError for invalid inputs (empty title, invalid enum values, etc.)
    - Format error responses consistently
    - _Requirements: 2.3, 4.2_
  
  - [ ] 5.3 Write property tests for error handling in `tests/test_errors.py`
    - **Property 8: Update non-existent task returns error**
    - **Property 16: Delete non-existent task returns error**
    - **Property 23: Invalid input produces descriptive errors**
    - **Property 28: Non-existent resource returns error**
    - **Validates: Requirements 2.3, 4.2, 6.2, 8.3**

- [ ] 6. Implement MCP server layer
  - [ ] 6.1 Create FastMCP server in `mcp_project/task_mcp_server.py`
    - Initialize FastMCP server instance with name "Task Management System"
    - Initialize TaskRepository and TaskManager instances
    - Set up database path from config
    - Call repository.initialize_database() on startup
    - _Requirements: 10.1_
  
  - [ ] 6.2 Implement MCP tool handlers in `task_mcp_server.py`
    - Register and implement `create_task` tool with @mcp.tool() decorator
    - Register and implement `update_task` tool with @mcp.tool() decorator
    - Register and implement `get_task` tool with @mcp.tool() decorator
    - Register and implement `list_tasks` tool with @mcp.tool() decorator
    - Register and implement `delete_task` tool with @mcp.tool() decorator
    - Register and implement `get_statistics` tool with @mcp.tool() decorator
    - Add try/except blocks for error handling in all tools
    - Format responses as JSON strings or Task model dictionaries
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 2.1, 2.2, 2.3, 2.4, 2.5, 3.1, 3.2, 3.3, 3.4, 3.5, 4.1, 4.2, 4.3, 4.4, 5.1, 5.2, 5.3, 5.4, 5.5_
  
  - [ ] 6.3 Implement MCP resource exposure in `task_mcp_server.py`
    - Register `tasks://all` resource with @mcp.resource() decorator
    - Register `tasks://{task_id}` resource pattern with @mcp.resource() decorator
    - Implement resource handlers that call TaskManager methods
    - Add error handling for non-existent resources
    - _Requirements: 8.1, 8.2, 8.3, 8.4_
  
  - [ ] 6.4 Add server entry point in `task_mcp_server.py`
    - Add `if __name__ == "__main__":` block
    - Call `mcp.run()` to start the server
    - _Requirements: 10.1_
  
  - [ ] 6.5 Write property tests for MCP protocol compliance in `tests/test_mcp_server.py`
    - **Property 30: MCP responses follow protocol format**
    - **Validates: Requirements 10.3**
  
  - [ ] 6.6 Write property tests for resource exposure in `tests/test_mcp_server.py`
    - **Property 26: Tasks resource returns all tasks**
    - **Property 27: Individual task resource returns complete details**
    - **Property 29: Resource reads reflect current state**
    - **Validates: Requirements 8.1, 8.2, 8.4**

- [ ] 7. Add logging and monitoring
  - [ ] 7.1 Configure logging infrastructure in `mcp_project/logging_config.py`
    - Set up logging configuration with file handler (task_mcp_server.log) and console handler
    - Configure log levels based on environment variable (default INFO)
    - Add structured logging format with timestamp, name, level, and message
    - Create setup_logging() function to initialize logging
    - _Requirements: 9.1, 9.2, 9.3, 9.4_
  
  - [ ] 7.2 Add operational logging throughout the codebase
    - Log server startup with configuration in task_mcp_server.py
    - Log tool invocations with parameters and execution time in each tool handler
    - Log errors with full context and stack traces in exception handlers
    - Log database operations at debug level in TaskRepository
    - _Requirements: 9.1, 9.2, 9.3, 9.4_
  
  - [ ] 7.3 Implement health check tool in `task_mcp_server.py`
    - Create `health_check` tool with @mcp.tool() decorator
    - Check database connectivity by attempting a simple query
    - Return system status information (database status, task count)
    - _Requirements: 9.5_

- [ ] 8. Create MCP client example
  - [ ] 8.1 Implement example agent client in `examples/task_agent_client.py`
    - Create client script using Strands Agent with MCPClient
    - Configure stdio_client to connect to task_mcp_server.py
    - Demonstrate invoking each tool (create_task, update_task, get_task, list_tasks, delete_task, get_statistics)
    - Add example workflow: create task → update status → query tasks → get statistics → delete task
    - Add comments explaining each step
    - _Requirements: All (demonstration)_
  
  - [ ] 8.2 Write integration tests in `tests/test_integration.py`
    - Test complete workflow: create → update → query → delete
    - Test concurrent task creation and updates
    - Test error scenarios (invalid inputs, non-existent tasks)
    - Test resource access through MCP protocol

- [ ] 9. Add documentation and configuration
  - [ ] 9.1 Create README.md in `mcp_project/`
    - Document installation steps (pip install -r requirements.txt)
    - Explain configuration options (DATABASE_PATH, LOG_LEVEL)
    - Provide usage examples for running the server
    - Show example tool invocations
    - Include troubleshooting guide for common issues
  
  - [ ] 9.2 Create configuration file examples
    - Create `.env.example` file with TASK_DB_PATH and LOG_LEVEL variables
    - Document all environment variables with descriptions
    - Include example values for development and production
  
  - [ ] 9.3 Add inline code documentation
    - Add docstrings to all classes (Task, TaskManager, TaskRepository)
    - Add docstrings to all methods with parameter and return type descriptions
    - Document complex logic with inline comments
    - Ensure all functions have proper type hints

- [ ] 10. Final checkpoint - Ensure all tests pass
  - Run all unit tests and verify they pass
  - Run all property-based tests and verify they pass
  - Test the complete system with example client
  - Verify logging output is correct
  - Ensure all tests pass, ask the user if questions arise
