# Learning Log – Zameen IQ Listings Service

This log tracks what I built, what I learned, what problems I ran into, and how I used AI as a learning mentor while working on the **Seaverse Python Developer Intern** project.

---

#Day 1
Planned: Virtual environment, FastAPI Hello World, Git repository,
GET /health
- Did:
  - Created a Python virtual environment (.venv).
  - Installed FastAPI and Uvicorn.
  - Created a basic FastAPI application.
  - Started the development server using Uvicorn.
  - Created a GET /health endpoint.
  - Tested the endpoint using the browser or Swagger UI.
  - Initialized a Git repository for version control.
- Learnt:
  - Why virtual environments are used to manage project
    dependencies.
  - What FastAPI is and how to create an application.
  - How @app.get() defines a GET API endpoint.
  - How Uvicorn runs the FastAPI application.
  - How to test an API using /docs.
  - Basic Git concepts such as repository initialization and
    tracking changes.
- Stuck on / how I solved it:
  - Initially, the python command was not recognized, so I used
    python3 to create the virtual environment.
  - Had some difficulty understanding how the FastAPI application
    connects with Uvicorn.
  - Solved these issues by checking terminal commands, understanding
    the project structure, and testing the application step by step.
- AI use (tool, what for):
  - ChatGPT: Used to understand FastAPI concepts, virtual
    environments, API endpoints, Uvicorn commands, and Git basics.
  - Asked for explanations and troubleshooting help instead of
    simply copying code.
Day 2 & 3
Planned: Database setup, Listing model, Pydantic schemas and
validation
- Did:
  - Configured SQLite as the database for the FastAPI project.
  - Created the database connection using SQLAlchemy.
  - Configured the SQLAlchemy engine and session.
  - Created the Base class for defining database models.
  - Created the Listing model with fields such as title, property
    type, state, district, area, price, owner name, and contact
    details.
  - Created Pydantic schemas such as ListingCreate,
    ListingUpdate, and ListingPublic.
  - Added validation for input fields using Pydantic.
  - Implemented basic normalization and validation for state names
    and phone numbers.
- Learnt:
  - Difference between a database model and a Pydantic schema.
  - How SQLAlchemy connects a Python application to a database.
  - Purpose of create_engine(), sessionmaker(), and
    DeclarativeBase.
  - How database columns are defined using mapped_column().
  - How Pydantic validates incoming request data.
  - Difference between required and optional fields.
  - How field_validator is used for custom validation.
  - Why separate schemas are used for creating, updating, and
    returning data.
- Stuck on / how I solved it:
  - Initially found it difficult to understand the relationship
    between SQLAlchemy models and Pydantic schemas.
  - Was confused about database sessions and how they are used in
    API endpoints.
  - Solved these difficulties by studying each component separately
    and understanding how the database model and schema work
    together.
- AI use (tool, what for):
  - ChatGPT: Used to understand SQLAlchemy database
    configuration, model creation, Pydantic schemas, and custom
    validation.
  - Asked for line-by-line code explanations and troubleshooting
    help.
  - Used AI as a learning assistant to understand why each component
    was needed rather than just copying code.
Day 4
Planned: Create and get-one endpoints
- Did:
  - Implemented the POST /listings endpoint to create a new
    property listing.
  - Used the ListingCreate Pydantic schema to validate incoming
    request data.
  - Created a SQLAlchemy Listing object using the validated data.
  - Saved the listing in the SQLite database using db.add() and
    db.commit().
  - Used db.refresh() to retrieve database-generated values.
  - Implemented the GET /listings/{listing_id} endpoint to
    retrieve a specific listing by ID.
  - Added a check to return HTTP 404 when the requested listing does
    not exist.
  - Used response_model to control the structure of API responses.
- Learnt:
  - Difference between POST and GET HTTP methods.
  - How FastAPI receives and validates request-body data.
  - How Depends(get_db) provides a database session to an
    endpoint.
  - How SQLAlchemy performs database insert and read operations.
  - Purpose of db.add(), db.commit(), and db.refresh().
  - How db.get() retrieves a database record using its primary
    key.
  - How HTTPException is used to handle errors.
  - Why response_model is used to define and validate API response
    data.
- Stuck on / how I solved it:
  - Initially found it difficult to understand how request data
    becomes a database record.
  - Was confused about the difference between db.add(),
    db.commit(), and db.refresh().
  - Had difficulty understanding how Depends(get_db) provides a
    database session.
  - Solved these issues by tracing the request flow step by step,
    from the API request to database storage and response
    generation.
- AI use (tool, what for):
  - ChatGPT: Used to understand POST and GET endpoint
    implementation.
  - Asked for line-by-line explanations of SQLAlchemy database
    operations.
  - Used AI to understand dependency injection, response models, and
    HTTP status codes.
  - Used AI for debugging and learning the purpose of each line of
    code rather than simply copying it.
Day 5
Planned: Update and soft delete, 404 and 409 cases
- Did:
  - Implemented the PATCH /listings/{listing_id} endpoint to
    update existing property listings.
  - Used the ListingUpdate Pydantic schema to validate update
    data.
  - Used model_dump(exclude_unset=True) to retrieve only the
    fields provided by the client.
  - Updated database records using SQLAlchemy.
  - Implemented soft deletion by setting is_deleted = True instead
    of permanently deleting a listing.
  - Added checks to return HTTP 404 when a listing does not exist.
  - Added business-rule checks to return HTTP 409 when an operation
    is not allowed.
- Learnt:
  - Difference between PUT and PATCH.
  - How partial updates work in FastAPI.
  - Purpose of model_dump(exclude_unset=True).
  - How setattr() dynamically updates object attributes.
  - Difference between hard delete and soft delete.
  - How HTTP 404 (Not Found) and HTTP 409 (Conflict) are used.
  - How business logic prevents invalid operations.
  - Why soft deletion is useful for retaining database records.
- Stuck on / how I solved it:
  - Initially found it difficult to understand how PATCH updates
    only the fields provided by the user.
  - Was confused about how exclude_unset=True works.
  - Found it difficult to understand the difference between hard
    delete and soft delete.
  - Solved these issues by using small examples and tracing how data
    changes in the database.
- AI use (tool, what for):
  - ChatGPT: Used to understand PATCH implementation, partial
    updates, and soft deletion.
  - Asked for explanations of model_dump(), setattr(), and
    SQLAlchemy update operations.
  - Used AI to understand HTTP error codes 404 and 409.
  - Used AI for debugging and understanding the business logic
    behind update and delete operations.
Day 6
Planned: Area conversion, price per sq ft, phone masking
- Did:
  - Implemented area conversion to convert different measurement
    units into square feet.
  - Added support for units such as sq_ft, sq_m, acre,
    hectare, guntha, and cent.
  - Implemented price-per-square-foot calculation.
  - Implemented phone number masking to protect the owner's contact
    information in API responses.
  - Integrated the calculated and formatted values into the listing
    response.
- Learnt:
  - How to write reusable utility functions.
  - How dictionary mappings can be used for unit conversions.
  - How to perform calculations using Python functions.
  - How to calculate price per square foot.
  - Why sensitive information should be protected in API responses.
  - How phone masking works using string operations.
- Stuck on / how I solved it:
  - Initially found it difficult to understand how different area
    units are converted into square feet.
  - Was confused about where to perform the price-per-square-foot
    calculation.
  - Needed clarification on why phone numbers should be masked.
  - Solved these issues by understanding the conversion formulas,
    separating calculations into reusable functions, and examining
    example inputs and outputs.
- AI use (tool, what for):
  - ChatGPT: Used to understand area conversion formulas and
    Python dictionary mappings.
  - Asked for explanations of price-per-square-foot calculations and
    phone masking.
  - Used AI to understand why utility functions and data protection
    are important in backend development.
Day 7 & 8
Planned: Search, filters, sorting, pagination
- Did:
  - Implemented filtering for listings based on state, district,
    property type, and status.
  - Added minimum and maximum price filters.
  - Added minimum and maximum area filters.
  - Implemented keyword search using listing title and locality.
  - Added sorting options such as price ascending, price descending,
    newest, and area descending.
  - Implemented pagination using limit and offset.
  - Added a total record count to the API response.
- Learnt:
  - Difference between filtering and searching.
  - How SQLAlchemy's where() condition works.
  - How and_() and or_() combine database conditions.
  - How ilike() performs case-insensitive searching.
  - How order_by() sorts database records.
  - How limit() and offset() implement pagination.
  - How func.count() and db.scalar() retrieve the total number
    of matching records.
  - How query parameters allow clients to customize API requests.
- Stuck on / how I solved it:
  - Initially found it difficult to build dynamic filters based on
    optional query parameters.
  - Was confused about the difference between db.scalar() and
    db.scalars().
  - Found it difficult to understand how sorting and pagination work
    together.
  - Solved these issues by learning each SQLAlchemy operation
    separately and testing different combinations of query
    parameters.
- AI use (tool, what for):
  - ChatGPT: Used to understand SQLAlchemy queries, filtering,
    searching, sorting, and pagination.
  - Asked for line-by-line explanations of select(), where(),
    or_(), order_by(), limit(), and offset().
  - Used AI to understand database query execution and troubleshoot
    incorrect results.
Day 9
Planned: Status workflow
- Did:
  - Implemented a listing status workflow using Python Enum.
  - Defined statuses such as DRAFT, SUBMITTED, VERIFIED, and
    REJECTED.
  - Created a dictionary to define allowed status transitions.
  - Implemented business logic to validate status changes.
  - Added handling for invalid status transitions using a custom
    exception.
  - Integrated status validation into the API endpoint.
  - Used HTTP 409 Conflict when a requested status transition is not
    allowed.
- Learnt:
  - What Enum is and why it is useful for predefined values.
  - How dictionaries and sets can represent allowed status
    transitions.
  - What business logic means in backend development.
  - How to separate business logic from API route functions using a
    service layer.
  - How custom exceptions work in Python.
  - How to handle invalid status transitions.
  - Why HTTP 409 Conflict is appropriate for certain business-rule
    violations.
- Stuck on / how I solved it:
  - Initially found it difficult to understand how to control the
    movement between different statuses.
  - Was confused about how dictionaries and sets work together to
    validate transitions.
  - Needed clarification on why business logic should be placed in a
    separate service file.
  - Solved these issues by creating a status transition table and
    testing valid and invalid transitions step by step.
- AI use (tool, what for):
  - ChatGPT: Used to understand Python Enum, dictionaries, sets,
    and custom exceptions.
  - Asked for explanations of status transition logic and
    service-layer architecture.
  - Used AI to test different workflow scenarios and understand HTTP
    409 error handling.
Day 10
Planned: Tests, logging, config, error format
- Did:
  - Set up automated testing using Pytest.
  - Created test cases for API endpoints and database operations.
  - Tested successful API requests and error scenarios.
  - Configured application settings using environment variables and
    a .env file.
  - Implemented logging to record application events and errors.
  - Standardized API error responses using a consistent JSON
    structure.
  - Added exception handling for HTTP errors and request validation
    errors.
- Learnt:
  - What automated testing is and why it is important.
  - How Pytest and FastAPI TestClient work together.
  - How fixtures are used to reuse test setup.
  - How dependency overrides allow tests to use a separate test
    database.
  - Difference between unit testing and API testing.
  - Why environment variables are used for configuration.
  - How Python logging works.
  - How exception handlers provide consistent error responses.
- Stuck on / how I solved it:
  - Initially found it difficult to understand how to test API
    endpoints without affecting the actual database.
  - Was confused about how Pytest fixtures and dependency overrides
    work.
  - Needed clarification on the difference between logging and
    printing.
  - Solved these issues by writing small test cases, using a
    separate test database, and understanding the purpose of each
    configuration component.
- AI use (tool, what for):
  - ChatGPT: Used to understand Pytest, TestClient, fixtures,
    and database dependency overrides.
  - Asked for help with logging configuration, environment
    variables, and exception handlers.
  - Used AI to understand test failures and debug errors.
  - Used AI to improve the consistency of API error responses.
Day 10
Planned: README, WALKTHROUGH.md, demo video, clean-up
- Did:
  - Prepared the project README with an overview and setup
    instructions.
  - Documented the project structure and API endpoints.
  - Created a WALKTHROUGH.md explaining the main application
    workflow.
  - Reviewed the project files and organized the code.
  - Removed unnecessary files and checked project dependencies.
  - Reviewed API functionality and tested important endpoints.
  - Prepared a demonstration plan to explain the project features.
- Learnt:
  - How to write clear technical documentation.
  - Importance of a README file in a software project.
  - How to document API endpoints and request/response examples.
  - How to explain project architecture and application workflows.
  - Why code cleanup and proper project organization matter.
  - How to present a backend project during a technical
    demonstration.
- Stuck on / how I solved it:
  - Initially found it difficult to decide what information should
    be included in the README.
  - Needed help organizing the project explanation into a clear
    sequence.
  - Found it challenging to explain the complete request flow from
    the API endpoint to the database.
  - Solved these issues by reviewing the project structure,
    documenting each feature separately, and preparing a
    step-by-step walkthrough.
- AI use (tool, what for):
  - ChatGPT: Used to organize README content and prepare
    technical documentation.
  - Asked for help explaining project architecture, database
    operations, and API workflows.
  - Used AI to review documentation and identify areas that needed
    clarification.
  - Used AI to prepare a project demonstration and practice
    explaining technical concepts for interviews.
Overall Learning Summary
During this project, I worked through the main stages of building a
backend application using Python, FastAPI, SQLAlchemy, SQLite, and
Pydantic.

Key areas covered:
- Python virtual environments and project setup.
- FastAPI routes and HTTP methods.
- SQLAlchemy database configuration and CRUD operations.
- Pydantic schemas and input validation.
- Error handling and HTTP status codes.
- Soft deletion and business-rule validation.
- Area conversion and calculated listing values.
- Search, filtering, sorting, and pagination.
- Status workflows and service-layer logic.
- Automated testing with Pytest.
- Logging, environment configuration, and API documentation.
Main takeaway: The project helped me understand how a backend API
receives requests, validates data, applies business rules, interacts
with a database, and returns structured responses.