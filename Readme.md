# CareerTrack AI

An intelligent job application tracking platform that helps job seekers organise applications, analyse resume compatibility and prepare for interviews using artificial intelligence.

## Planned Features

- User authentication and profile management
- Job application tracking
- Application status history
- Resume management
- AI-powered resume matching
- Skill-gap analysis
- Personalised interview preparation
- Application analytics

## Technology Stack

- Backend: Python, Django, Django REST Framework
- Frontend: React.js, Tailwind CSS
- Database: PostgreSQL
- AI Integration: Groq API
- Deployment: Render, Vercel, Neon

## Development Status

Currently under development.

### Day 1

- Initial Django project setup
- Environment variable configuration
- REST API health-check endpoint
- Automated health-check tests
- Git repository initialisation

## Author

Kshitij Kulkarni

### Day 2 – Custom User Model and Profile Management

Objective

Implement a scalable user management system using Django's custom authentication model and automatic profile management.

Features Implemented

Custom User model using Django's AbstractUser.

Email-based authentication instead of username-based authentication.

Custom User Manager for creating users and superusers.

User Profile model with a one-to-one relationship.

Automatic profile creation using Django signals.

Custom Django admin configuration for users and profiles.

Database migrations for the accounts application.

Automated unit tests for user and profile management.

Technologies Used

Python

Django

Django ORM

Django Authentication System

Django Signals

SQLite

Git and GitHub

Application Structure

backend/
├── accounts/
│   ├── migrations/
│   │   ├── __init__.py
│   │   └── 0001_initial.py
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── managers.py
│   ├── models.py
│   ├── signals.py
│   ├── tests.py
│   └── views.py
└── config/
    └── settings.py

Database Design

Model

Responsibility

User

Stores user identity and authentication information

Profile

Stores additional user-specific information

Relationship: User → Profile (One-to-One)

Database Migration

python manage.py makemigrations
python manage.py migrate
python manage.py showmigrations

Custom User Model Configuration

AUTH_USER_MODEL = "accounts.User"

Testing

Automated tests were added to verify user and profile management functionality.

Run the accounts tests using:

python manage.py test accounts

Check Django configuration using:

python manage.py check

Key Concepts Learned

Custom authentication models

Custom model managers

Email-based authentication

Password hashing

One-to-one database relationships

Django ORM

Django signals and the post_save signal

Database migrations

Django admin customization

Automated unit testing


Create accounts application

Implement custom User model

Implement custom User Manager

Create Profile model

Implement Django signals

Configure Django admin

Generate initial database migration

Write automated unit tests

Commit changes using Git

### Day 3 — User Registration API

- Implemented user registration using Django REST Framework.
- Created a custom registration ModelSerializer.
- Added email normalisation and duplicate email validation.
- Integrated Django's built-in password validators.
- Implemented password confirmation and secure password hashing.
- Added atomic database transactions.
- Configured basic registration API throttling.
- Implemented automatic profile creation through Django signals.
- Added 13 automated registration API tests.

**API Endpoint**

`POST /api/auth/register/`

**Expected HTTP Status Codes**

- 201 Created — Successful registration
- 400 Bad Request — Invalid registration data
- 405 Method Not Allowed — Unsupported HTTP method
- 429 Too Many Requests — Rate limit exceeded


### Day 4 — JWT Authentication

- Integrated Django REST Framework SimpleJWT.
- Implemented email-based JWT login.
- Configured access and refresh token lifetimes.
- Implemented refresh-token rotation and blacklisting.
- Added secure logout with refresh-token ownership validation.
- Implemented authenticated current-user endpoint.
- Configured authentication endpoint rate limiting.
- Added a separate JWT signing key using environment variables.
- Added 17 automated authentication and security tests.

#### Authentication Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register/` | Register a new user |
| POST | `/api/auth/login/` | Obtain access and refresh tokens |
| POST | `/api/auth/refresh/` | Refresh and rotate tokens |
| POST | `/api/auth/logout/` | Blacklist refresh token |
| GET | `/api/auth/me/` | Retrieve authenticated user |

#### Token Configuration

- Access token lifetime: 15 minutes
- Refresh token lifetime: 7 days
- Refresh-token rotation: Enabled
- Blacklisting after rotation: Enabled
- Authentication scheme: Bearer JWT

#### Known Limitations

Logout revokes refresh tokens but does not immediately revoke existing access tokens. Production browser token storage, HTTPS, email verification and password reset will be addressed in subsequent development phases.

### Day 5 — User Profile Management

- Implemented authenticated profile retrieval and partial updates.
- Created nested serializers for User and Profile models.
- Implemented writable nested serialization.
- Introduced Django REST Framework GenericAPIView.
- Added field-level validation for phone numbers, experience and social URLs.
- Implemented atomic database updates.
- Enforced user-level data isolation using the authenticated request user.
- Protected sensitive and administrative fields from unauthorised modification.
- Added 17 automated profile management and security tests.

#### Profile Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/auth/profile/` | Retrieve authenticated user's profile |
| PATCH | `/api/auth/profile/` | Partially update authenticated user's profile |

Both endpoints require a valid JWT access token.

#### Profile Features

- Personal information
- Contact information
- Education
- Technical skills
- Professional experience
- Target job role
- LinkedIn and GitHub URLs

#### Security

Profile operations are restricted to the authenticated user. Email, password, administrative privileges and database identifiers cannot be modified through the profile endpoint.


### Day 6 — Job Application Tracker Database Foundation

- Created a dedicated Django jobs application.
- Implemented the JobApplication database model.
- Established a one-to-many relationship between users and job applications using ForeignKey.
- Implemented TextChoices for application status, work mode, employment type, priority, source and currency.
- Added decimal-based salary fields and application tracking information.
- Implemented model-level validation and database-level salary constraints.
- Added composite database indexes for user-specific queries.
- Configured Django admin with search, filters, autocomplete and optimised related-object retrieval.
- Created and applied initial database migrations.
- Added 20 automated model tests.

#### Supported Application Statuses

Saved → Applied → Shortlisted → Interview → Offer → Accepted

Rejected and Withdrawn statuses are also supported.

#### Database Integrity

- Job applications belong to registered users.
- Related applications are deleted when their owner is deleted.
- Negative salary values are prohibited.
- Maximum salary cannot be lower than minimum salary.
- Future application submission dates are rejected during model validation.

#### Testing

- Existing automated tests: 56
- New model tests: 20
- Total automated tests: 76
REST API implementation will be introduced in the next development phase.

### Day 7 — Job Application CRUD REST APIs

- Implemented JobApplicationSerializer using Django REST Framework ModelSerializer.
- Added human-readable display fields for status, priority, work mode and employment type.
- Implemented field-level and cross-field validation.
- Added partial-update validation using existing model values.
- Implemented ListCreateAPIView and RetrieveUpdateDestroyAPIView.
- Configured JWT-protected job application endpoints.
- Implemented user-specific querysets and automatic ownership assignment.
- Protected application ownership against client-side manipulation.
- Configured application-level URL routing and URL namespaces.
- Tested CRUD operations, invalid inputs and cross-user access using Postman.
- Added 32 automated API tests.

#### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/jobs/ | Create a job application |
| GET | /api/jobs/ | List authenticated user's applications |
| GET | /api/jobs/{id}/ | Retrieve a job application |
| PUT | /api/jobs/{id}/ | Update a job application |
| PATCH | /api/jobs/{id}/ | Partially update a job application |
| DELETE | /api/jobs/{id}/ | Delete a job application |

#### Security

- All job application endpoints require JWT authentication.
- Users can only access applications belonging to their accounts.
- Application ownership is assigned automatically by the backend.
- Ownership and timestamp fields are read-only.
- Unauthorized cross-user object requests return HTTP 404.

#### Automated Testing

- Existing core and accounts tests: 56
- Job application model tests: 20
- Job application API tests: 32
- Total automated tests: 108

The next development phase will introduce DRF ViewSets, routers and further API architecture improvements.


### Day 8 — DRF ViewSets, Routers and API Refactoring

- Refactored existing generic API views into a consolidated JobApplicationViewSet.
- Implemented all standard CRUD operations using Django REST Framework ModelViewSet.
- Replaced manual URL routing with SimpleRouter.
- Preserved existing public CRUD endpoints.
- Implemented reusable IsOwner object-level permissions.
- Retained JWT authentication, user-scoped querysets and automatic ownership assignment.
- Added dynamic serializer selection using get_serializer_class().
- Implemented a dedicated JobStatusUpdateSerializer.
- Added custom collection-level and detail-level actions.
- Implemented application summary statistics using conditional database aggregation.
- Added active application filtering with pagination-compatible responses.
- Optimized summary calculations into a single job application database query.
- Preserved existing CRUD regression tests.
- Added 24 automated tests for routers, custom actions, permissions and query efficiency.

#### Custom API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/jobs/summary/ | Retrieve application statistics |
| GET | /api/jobs/active/ | Retrieve active applications |
| PATCH | /api/jobs/{id}/update-status/ | Update application status |

#### Security

- All job application endpoints require JWT authentication.
- User-specific querysets prevent cross-user data exposure.
- Reusable object-level permissions provide additional ownership verification.
- Dedicated status serializers prevent modification of unrelated fields.
- Unauthorized cross-user object requests return HTTP 404.

#### Query Optimization

Application summary statistics are calculated using Django ORM conditional aggregation rather than individual count queries for each status.

#### Automated Testing

- Core and account tests: 56
- Job application model tests: 20
- Job application CRUD API tests: 32
- ViewSet and permission tests: 24
- Total automated tests: 132

The next development phase will introduce advanced filtering, searching, ordering and pagination.


### Day 9 — Advanced Filtering, Search, Ordering and Pagination

- Integrated django-filter with Django REST Framework.
- Implemented JobApplicationFilter using FilterSet.
- Added structured filtering by status, priority, work mode, employment type and source.
- Implemented case-insensitive company, job title and location filters.
- Added salary and date range filtering.
- Implemented custom boolean filters for interviews, follow-ups and active applications.
- Added multi-field text searching using SearchFilter.
- Implemented stable ordering with an explicit primary key tie-breaker.
- Added page-number pagination with configurable page size.
- Restricted filtering to collection-level actions.
- Preserved JWT authentication and user-specific queryset isolation.
- Updated existing CRUD tests for paginated responses.
- Added 31 automated tests covering filters, search, ordering, pagination, validation, security and query efficiency.

#### Supported Query Parameters

| Parameter | Description |
|---|---|
| status | Filter by application status |
| priority | Filter by application priority |
| work_mode | Filter by work mode |
| employment_type | Filter by employment type |
| source | Filter by application source |
| company | Partial company name match |
| job_title | Partial job title match |
| location | Partial location match |
| min_salary | Minimum recorded salary |
| max_salary | Maximum recorded salary |
| applied_from | Application date lower boundary |
| applied_to | Application date upper boundary |
| interview_from | Interview date lower boundary |
| interview_to | Interview date upper boundary |
| has_interview | Filter by interview date availability |
| has_follow_up | Filter by follow-up date availability |
| is_active | Filter active or inactive applications |
| search | Search across application text fields |
| ordering | Sort results using permitted fields |
| page | Requested page number |
| page_size | Number of records per page |

#### Pagination Configuration

- Default page size: 10
- Maximum page size: 100
- Pagination type: PageNumberPagination
- Response fields: count, next, previous and results

#### Example API Request

GET /api/jobs/?status=applied&priority=high&search=python&ordering=-created_at&page=1&page_size=10

#### Security and Performance

- All application queries remain scoped to the authenticated user.
- Client-controlled parameters cannot override resource ownership.
- Filtering and ordering are performed through database QuerySets.
- Paginated collection responses retrieve only the requested page.
- Summary statistics remain independent of collection filters.
- Detail endpoints remain unaffected by collection query parameters.

#### Automated Testing

- Core and account tests: 56
- Job application model tests: 20
- Job application CRUD API tests: 32
- ViewSet and permission tests: 24
- Filtering and pagination tests: 31
- Total automated tests: 163

The next development phase will introduce application status history, audit tracking and backend regression verification.



### Day 10 — Application Status History and Audit Tracking

- Implemented the JobStatusHistory database model.
- Established a one-to-many relationship between job applications and status history records.
- Added foreign key relationships for tracking the responsible user.
- Implemented database constraints to prevent identical status transitions.
- Added composite indexes for chronological history retrieval.
- Introduced a service layer for application creation and updates.
- Implemented atomic database transactions for application and history persistence.
- Added status change detection to prevent duplicate history records.
- Integrated history tracking with POST, PUT, PATCH and custom status update operations.
- Implemented read-only history serializers and API endpoints.
- Reused existing pagination configuration for application history.
- Added read-only Django admin support for status history.
- Preserved JWT authentication and user-specific resource isolation.
- Added automated tests for transaction rollback, model relationships, security and query efficiency.

#### New API Endpoint

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/jobs/{id}/history/ | Retrieve paginated application status history |

#### Architecture

ViewSet → Serializer → Service Layer → Django ORM → Database

#### Transaction Management

Application status updates and corresponding history records are persisted atomically. If history creation fails, the application update is rolled back.

#### Audit Tracking Behaviour

- New applications receive an initial history record.
- Status transitions generate additional history records.
- Non-status updates do not generate history records.
- Repeated status values do not generate duplicate records.
- History records cannot be modified directly through the REST API.
- Existing applications begin recording history from their next status change.
- Deleting an application also deletes its associated history.

#### Automated Testing

- Core and account tests: 56
- Job application model tests: 20
- CRUD API tests: 32
- ViewSet and permission tests: 24
- Filtering and pagination tests: 31
- History and transaction tests: 25
- Total automated tests: 188

The initial backend development phase is complete. The next phase introduces React, Vite and frontend integration.


### Day 11 — React Frontend Foundation

- Initialized the React frontend using Vite and JavaScript.
- Configured Node.js and npm-based dependency management.
- Integrated Tailwind CSS v4 using the Vite plugin.
- Established a feature-based frontend folder architecture.
- Implemented functional React components using JSX.
- Implemented props, component composition and local state management.
- Created reusable Button, Card, Badge and EmptyState components.
- Implemented dashboard statistics and job application components.
- Added mock application data aligned with the Django REST API field names.
- Implemented client-side search, status filtering and filter reset functionality.
- Added responsive layouts and accessible form labels.
- Configured frontend environment variables.
- Verified ESLint and production build commands.
- Preserved the existing backend architecture and automated test suite.

#### Frontend Technology Stack

- React
- JavaScript
- Vite
- Tailwind CSS
- ESLint
- Node.js and npm

#### Running the Frontend

```bash
cd frontend
npm ci
npm run dev
```

Development URL: http://localhost:5173

#### Frontend Environment Variables

Copy `.env.example` to `.env` and configure the public application name and backend API base URL.

#### Code Quality and Production Build

```bash
npm run lint
npm run build
npm run preview
```

#### Testing

- Backend automated tests: 188
- Frontend: Manual component, search, filtering, responsive layout and production build verification.

The frontend currently uses mock data. Backend API integration and authentication will be implemented in subsequent development phases.


### Day 12 — React Router and Responsive Application Layout

- Installed React Router DOM and Lucide React.
- Configured BrowserRouter and centralized application routing.
- Implemented declarative routing using Routes and Route.
- Implemented nested routes, index routes and wildcard routes.
- Created a reusable application layout using Outlet.
- Implemented a responsive desktop sidebar and mobile navigation drawer.
- Added active navigation highlighting using NavLink.
- Implemented dynamic navbar breadcrumbs using useLocation.
- Centralized navigation configuration.
- Created reusable PageHeader and PlaceholderPage components.
- Added placeholder pages for Applications, Resumes, AI Matching, Analytics, Profile and Settings.
- Implemented a custom 404 page with dashboard navigation.
- Refactored the existing dashboard to use the shared application layout.
- Preserved dashboard statistics, search and filtering functionality.
- Verified responsive navigation, keyboard accessibility and browser history behavior.
- Verified ESLint, production build and backend regression tests.

#### Frontend Routes

| Route | Page |
|---|---|
| `/` | Redirect to Dashboard |
| `/dashboard` | Dashboard |
| `/applications` | Job Applications |
| `/resumes` | Resume Management |
| `/ai-matching` | AI Resume Matching |
| `/analytics` | Analytics |
| `/profile` | User Profile |
| `/settings` | Application Settings |
| `*` | Page Not Found |

#### Testing

- Backend automated tests: 188
- Frontend: 27 manual routing and regression checks.
- ESLint and production build verification.

Authentication and live backend API integration will be implemented in subsequent development phases.


### Day 13 — Authentication UI and Form Validation

- Implemented a dedicated responsive authentication layout.
- Created login and registration pages using controlled React forms.
- Implemented reusable FormInput, PasswordInput, FormAlert and SubmitButton components.
- Added password visibility toggles and accessible input labels.
- Created a reusable useAuthForm custom hook for authentication form state.
- Implemented client-side email, required-field, password-length and password-confirmation validation.
- Added email normalization while preserving password characters.
- Implemented loading, success and error states.
- Added duplicate submission prevention.
- Created a simulated authentication service for frontend verification.
- Configured authentication routes using React Router and nested layouts.
- Added authentication navigation to the application navbar.
- Verified responsive behavior, keyboard navigation and existing application functionality.

#### Authentication Routes

| Route | Component |
|---|---|
| `/login` | Login |
| `/register` | Register |

#### Testing

- Backend automated regression tests: 188.
- Frontend manual verification: 36 checks.
- ESLint verification.
- Production build and preview verification.

#### Current Limitations

Authentication submissions are simulated. No real user accounts, JWT tokens or authenticated sessions are created by the frontend. Real Django REST API integration, authentication context, token management and protected routes will be implemented on Day 14.