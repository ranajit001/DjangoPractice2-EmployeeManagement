# Django REST learning project

This project is a small Django backend for learning how a request becomes a response, first with Django alone and then with Django REST Framework (DRF). It contains `Student` and `Employee` models and demonstrates several ways to build API views.

Use this README as a map when returning to the project: start with the request flow and active routes, then compare the plain Django example with the DRF approaches.

## Contents

- [Project structure](#project-structure)
- [Run the project](#run-the-project)
- [How a request flows](#how-a-request-flows)
- [Models and serializers](#models-and-serializers)
- [Routes that are active now](#routes-that-are-active-now)
- [API without Django REST Framework](#api-without-django-rest-framework)
- [API with Django REST Framework](#api-with-django-rest-framework)
  - [Function-based view with `@api_view`](#1-function-based-view-with-api_view)
  - [Class-based view with `APIView`](#2-class-based-view-with-apiview)
  - [`GenericAPIView` and mixins](#3-genericapiview-and-mixins)
  - [Concrete generic views](#4-concrete-generic-views)
  - [`ViewSet` and `ModelViewSet`](#5-viewset-and-modelviewset)
- [HTTP methods and status codes](#http-methods-and-status-codes)
- [How to add or change an endpoint](#how-to-add-or-change-an-endpoint)
- [Common terms](#common-terms)

## Project structure

```text
rest/
├── manage.py
├── db.sqlite3
├── django_rest_main/
│   ├── settings.py          # Installed apps, middleware, database, project settings
│   └── urls.py              # Top-level URL routing
├── students/
│   ├── models.py            # Student database model
│   ├── views.py             # Small plain-Django example
│   └── urls.py              # URL for the plain-Django example
├── employees/
│   ├── models.py            # Employee database model
│   └── views.py
└── api/
    ├── serializers.py       # DRF model serializers
    ├── views.py             # DRF student views and employee viewset
    └── urls.py              # DRF routes and employee router
```

The main code to read is:

1. `django_rest_main/urls.py` — where the project's URL prefixes are connected.
2. `api/urls.py` — where the API URLs point to views and where the employee router is registered.
3. `api/views.py` — what each API request does.
4. `api/serializers.py` — how model objects and JSON data are converted and validated.
5. `students/models.py` and `employees/models.py` — the database fields.

## Run the project

From the project directory, activate the existing virtual environment and start Django:

```bash
source .env/bin/activate
python manage.py migrate
python manage.py runserver
```

The development server normally runs at `http://127.0.0.1:8000/`. The project uses SQLite (`db.sqlite3`).

## How a request flows

For a DRF student request such as `GET /api/v1/students/`, the flow is:

```text
HTTP request
  -> django_rest_main/urls.py
  -> api/urls.py
  -> api/views.py
  -> Student model / database
  -> StudentSerializer
  -> DRF Response
  -> JSON response to the client
```

Each layer has one main job:

| Layer | Responsibility |
|---|---|
| Project URL configuration | Chooses which app's URL configuration receives a path. |
| App URL configuration | Chooses a view for the rest of the path. |
| View | Chooses the operation based on the HTTP method and coordinates the work. |
| Model/queryset | Reads, creates, changes, or deletes database records. |
| Serializer (DRF) | Converts model data to response data and validates incoming data. |
| Response | Sends data and an HTTP status code back to the client. |

The plain-Django example follows the same routing and model flow, but the view itself must do the JSON parsing, validation, and response formatting.

## Models and serializers

The `Student` model in `students/models.py` has:

| Field | Meaning |
|---|---|
| `id` | Django's automatically generated primary key. |
| `student_id` | Student identifier, up to 10 characters. |
| `name` | Student name, up to 50 characters. |
| `branch` | Branch name, up to 50 characters. |

The `Employee` model in `employees/models.py` has an automatic `id`, plus `emp_id`, `emp_name`, and `designation`.

`api/serializers.py` defines `StudentSerializer` and `EmployeeSerializer` as `ModelSerializer`s. A model serializer uses its model's fields to convert and validate data. In this project, `fields = "__all__"` includes every model field, including the generated `id`.

Common serializer usage:

```python
# One model instance -> serialized representation
serializer = StudentSerializer(student)
data = serializer.data

# Queryset -> list of serialized representations
serializer = StudentSerializer(students, many=True)
data = serializer.data

# Incoming data -> validate, then create
serializer = StudentSerializer(data=request.data)
if serializer.is_valid():
    student = serializer.save()
```

For an update, pass the existing instance first:

```python
# PUT: full update; all required fields should be provided
serializer = StudentSerializer(student, data=request.data)

# PATCH: partial update; omitted fields remain unchanged
serializer = StudentSerializer(student, data=request.data, partial=True)
```

Always return `serializer.errors` when validation fails. Do not call `save()` until `is_valid()` succeeds.

## Routes that are active now

`django_rest_main/urls.py` includes two separate URL families:

```python
path("students", include("students.urls"))
path("api/v1/", include("api.urls"))
```

The first is a plain-Django example. The second is the DRF API.

| Method | URL | Current behavior |
|---|---|---|
| `GET` | `/students` | Plain Django view returns a small hard-coded JSON object. It does not query the `Student` model. |
| `GET`, `POST` | `/api/v1/students/` | DRF function view lists students or creates one. |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/v1/students/<pk>/` | DRF function view reads, updates, or deletes one student. |
| `GET`, `POST` | `/api/v1/employees/` | Active `EmployeeViewset` lists employees or creates one. |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/v1/employees/<pk>/` | Active `EmployeeViewset` retrieves, updates, or deletes one employee. |

The employee `APIView`, mixin, generic-view, and plain `ViewSet` code in `api/views.py` is commented out. Those sections are learning examples, not active endpoints. The active employee implementation is `EmployeeViewset`, a `ModelViewSet`, registered with a router in `api/urls.py`.

## API without Django REST Framework

Django itself can return JSON using `JsonResponse`. You must do more work by hand than with DRF:

- Read and parse the request body.
- Validate the input and decide which fields are allowed.
- Convert model instances to JSON-compatible values.
- Return appropriate status codes and handle missing records.

The current small example is in `students/views.py`:

```python
def students(request):
    data = {"id": 1, "name": "sumon"}
    return JsonResponse(data)
```

It is a plain Django view, but it returns fixed data rather than performing model CRUD. The following is a complete **learning example** of plain-Django CRUD for the existing `Student` model. It is not currently wired into the project; use it as an alternative to the DRF student views.

```python
# students/views.py
import json

from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_http_methods

from .models import Student

FIELDS = {
    "student_id": 10,
    "name": 50,
    "branch": 50,
}


def parse_student_data(request, *, partial=False):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None, {"body": "Request body must contain valid JSON."}

    if not isinstance(data, dict):
        return None, {"body": "JSON body must be an object."}

    unknown_fields = set(data) - set(FIELDS)
    if unknown_fields:
        return None, {"fields": f"Unknown fields: {', '.join(sorted(unknown_fields))}."}

    if not partial:
        missing_fields = set(FIELDS) - set(data)
        if missing_fields:
            return None, {"fields": f"Required fields: {', '.join(sorted(missing_fields))}."}

    errors = {}
    for field, value in data.items():
        if not isinstance(value, str):
            errors[field] = "Must be a string."
        elif not value.strip():
            errors[field] = "Must not be empty."
        elif len(value) > FIELDS[field]:
            errors[field] = f"Must be at most {FIELDS[field]} characters."

    if errors:
        return None, errors
    return data, None


def student_to_dict(student):
    return {
        "id": student.pk,
        "student_id": student.student_id,
        "name": student.name,
        "branch": student.branch,
    }


@require_http_methods(["GET", "POST"])
def student_list(request):
    if request.method == "GET":
        data = [student_to_dict(student) for student in Student.objects.all()]
        return JsonResponse(data, safe=False)

    data, errors = parse_student_data(request)
    if errors:
        return JsonResponse(errors, status=400)

    student = Student.objects.create(**data)
    return JsonResponse(student_to_dict(student), status=201)


@require_http_methods(["GET", "PUT", "PATCH", "DELETE"])
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)

    if request.method == "GET":
        return JsonResponse(student_to_dict(student))

    if request.method == "DELETE":
        student.delete()
        return HttpResponse(status=204)

    partial = request.method == "PATCH"
    data, errors = parse_student_data(request, partial=partial)
    if errors:
        return JsonResponse(errors, status=400)

    for field, value in data.items():
        setattr(student, field, value)
    student.save()
    return JsonResponse(student_to_dict(student))
```

To route that example, use the following in `students/urls.py`:

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.student_list, name="student-list"),
    path("<int:pk>/", views.student_detail, name="student-detail"),
]
```

The project's existing top-level prefix is `students` (without a trailing slash). A common cleanup would be to use `path("students/", ...)` in `django_rest_main/urls.py`, then the example endpoints would be `/students/` and `/students/<pk>/`. Do not wire this plain-Django example over the DRF endpoints unless you intentionally want to replace them.

Notice the extra manual code: `parse_student_data` validates input, `student_to_dict` serializes the model, and each view decides how to respond. DRF serializers and generic views provide standard versions of much of this work.

## API with Django REST Framework

DRF adds `Request`, `Response`, serializers, API exceptions, authentication/permission hooks, and reusable view classes. `request.data` reads parsed request data, while `Response` renders the return value as JSON (or another negotiated format).

The same API can be written in different styles. These are **alternatives**, not layers that must all be used at once. The project currently uses a function-based DRF view for students and a `ModelViewSet` for employees.

### 1. Function-based view with `@api_view`

Use this for small APIs where you want to see the method branching explicitly. This style is currently used for students in `api/views.py`.

```python
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from students.models import Student
from .serializers import StudentSerializer


@api_view(["GET", "POST"])
def student_list(request):
    if request.method == "GET":
        students = Student.objects.all()
        serializer = StudentSerializer(students, many=True)
        return Response(serializer.data)

    serializer = StudentSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "PUT", "PATCH", "DELETE"])
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)

    if request.method == "GET":
        return Response(StudentSerializer(student).data)

    if request.method == "DELETE":
        student.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    partial = request.method == "PATCH"
    serializer = StudentSerializer(
        student,
        data=request.data,
        partial=partial,
    )
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
```

Wire it using explicit paths:

```python
path("students/", views.student_list, name="student-list"),
path("students/<int:pk>/", views.student_detail, name="student-detail"),
```

In the current `studentDetailView`, the `PUT` validation-failure branch does not return `serializer.errors`; the example above handles failures for both `PUT` and `PATCH`.

### 2. Class-based view with `APIView`

Use `APIView` when you want class-based organization but need to define each HTTP method's behavior yourself.

```python
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from students.models import Student
from .serializers import StudentSerializer


class StudentList(APIView):
    def get(self, request):
        students = Student.objects.all()
        serializer = StudentSerializer(students, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = StudentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class StudentDetail(APIView):
    def get_object(self, pk):
        return get_object_or_404(Student, pk=pk)

    def get(self, request, pk):
        serializer = StudentSerializer(self.get_object(pk))
        return Response(serializer.data)

    def put(self, request, pk):
        return self.update(request, pk, partial=False)

    def patch(self, request, pk):
        return self.update(request, pk, partial=True)

    def update(self, request, pk, *, partial):
        student = self.get_object(pk)
        serializer = StudentSerializer(student, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        self.get_object(pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
```

Class-based views must be connected with `.as_view()`:

```python
path("students/", StudentList.as_view(), name="student-list"),
path("students/<int:pk>/", StudentDetail.as_view(), name="student-detail"),
```

`APIView` supplies DRF's request/response behavior and method dispatch. It does not automatically implement model CRUD.

### 3. `GenericAPIView` and mixins

Use this when you want reusable CRUD operations but want to choose which operations each view supports.

`GenericAPIView` provides shared facilities such as `queryset`, `serializer_class`, `get_queryset()`, `get_object()`, and serializer helpers. Mixins provide operations:

| Mixin | Operation |
|---|---|
| `ListModelMixin` | `list()` |
| `CreateModelMixin` | `create()` |
| `RetrieveModelMixin` | `retrieve()` |
| `UpdateModelMixin` | `update()` and `partial_update()` |
| `DestroyModelMixin` | `destroy()` |

Collection and detail views can be composed separately:

```python
from rest_framework import generics, mixins

from employees.models import Employee
from .serializers import EmployeeSerializer


class EmployeeList(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    generics.GenericAPIView,
):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer

    def get(self, request, *args, **kwargs):
        return self.list(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        return self.create(request, *args, **kwargs)


class EmployeeDetail(
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    generics.GenericAPIView,
):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer

    def get(self, request, *args, **kwargs):
        return self.retrieve(request, *args, **kwargs)

    def put(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)

    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)

    def delete(self, request, *args, **kwargs):
        return self.destroy(request, *args, **kwargs)
```

Wire these classes with explicit URL patterns:

```python
path("employees/", EmployeeList.as_view(), name="employee-list"),
path("employees/<int:pk>/", EmployeeDetail.as_view(), name="employee-detail"),
```

The pattern is: define the base queryset and serializer, then connect HTTP methods to mixin methods. Mixins do not create URL patterns by themselves.

### 4. Concrete generic views

For standard CRUD patterns, concrete generic views combine `GenericAPIView` and the appropriate mixins for you. This is shorter than writing the mixin dispatch methods.

```python
from rest_framework import generics

from employees.models import Employee
from .serializers import EmployeeSerializer


class EmployeeList(generics.ListCreateAPIView):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer


class EmployeeDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer
```

Use the same explicit URL patterns as the mixin example:

```python
path("employees/", EmployeeList.as_view(), name="employee-list"),
path("employees/<int:pk>/", EmployeeDetail.as_view(), name="employee-detail"),
```

Useful built-in classes:

| Class | Operations |
|---|---|
| `ListAPIView` | List |
| `CreateAPIView` | Create |
| `RetrieveAPIView` | Retrieve one |
| `UpdateAPIView` | Update one |
| `DestroyAPIView` | Delete one |
| `ListCreateAPIView` | List and create |
| `RetrieveUpdateDestroyAPIView` | Retrieve, update, and delete one |

Choose a concrete class when its behavior matches the endpoint. Override hooks such as `get_queryset()` or `perform_create()` when you need controlled customization.

### 5. `ViewSet` and `ModelViewSet`

A viewset groups resource actions in a class. A router maps its actions to URLs and HTTP methods.

#### Plain `ViewSet`

Choose `ViewSet` when router-generated URLs are useful but the action behavior is custom. You implement the actions yourself:

```python
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.response import Response

from employees.models import Employee
from .serializers import EmployeeSerializer


class EmployeeViewSet(viewsets.ViewSet):
    def list(self, request):
        employees = Employee.objects.all()
        serializer = EmployeeSerializer(employees, many=True)
        return Response(serializer.data)

    def create(self, request):
        serializer = EmployeeSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def retrieve(self, request, pk=None):
        employee = get_object_or_404(Employee, pk=pk)
        return Response(EmployeeSerializer(employee).data)

    def update(self, request, pk=None):
        employee = get_object_or_404(Employee, pk=pk)
        serializer = EmployeeSerializer(employee, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def partial_update(self, request, pk=None):
        employee = get_object_or_404(Employee, pk=pk)
        serializer = EmployeeSerializer(employee, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, pk=None):
        get_object_or_404(Employee, pk=pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
```

#### `ModelViewSet`

For standard model CRUD, `ModelViewSet` provides the usual actions. The active `EmployeeViewset` in `api/views.py` uses this approach:

```python
from rest_framework import viewsets

from employees.models import Employee
from .serializers import EmployeeSerializer


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer
```

Register either kind of viewset with a router in `api/urls.py`:

```python
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register("employees", EmployeeViewSet, basename="employee")

urlpatterns = [
    path("", include(router.urls)),
]
```

The project URL configuration already includes `api.urls` at `/api/v1/`, so the router URLs become `/api/v1/employees/` and `/api/v1/employees/<pk>/`.

Common actions and HTTP methods:

| URL shape | HTTP method | ViewSet action |
|---|---|---|
| Collection | `GET` | `list` |
| Collection | `POST` | `create` |
| Detail | `GET` | `retrieve` |
| Detail | `PUT` | `update` |
| Detail | `PATCH` | `partial_update` |
| Detail | `DELETE` | `destroy` |

Important: the action for deletion is named `destroy`, not `delete`. A `ModelViewSet` also handles these standard actions without you writing each method.

## HTTP methods and status codes

| Method | Meaning | Typical success status |
|---|---|---|
| `GET` | Read a collection or one record. | `200 OK` |
| `POST` | Create a record. | `201 Created` |
| `PUT` | Replace/update a record; provide all required fields. | `200 OK` |
| `PATCH` | Partially update a record; omitted fields stay the same. | `200 OK` |
| `DELETE` | Delete a record. | `204 No Content` |

Common error statuses:

- `400 Bad Request` — request data is invalid.
- `404 Not Found` — the requested record does not exist.
- `405 Method Not Allowed` — the endpoint does not support that HTTP method.

## How to add or change an endpoint

1. Decide what resource and operations are needed. Separate collection URLs from detail URLs.
2. Choose one view style. Start with a function view for explicit/simple logic, a concrete generic view for conventional CRUD, or a `ModelViewSet` for router-based model CRUD.
3. Confirm the model fields in `students/models.py` or `employees/models.py`.
4. For DRF, define or reuse a serializer in `api/serializers.py`.
5. Implement method handling and return validation errors with `400`.
6. Add explicit routes in the app URL file, or register a viewset with a router.
7. Check the prefix in `django_rest_main/urls.py`; it is easy to overlook a prefix when calculating the final URL.
8. Test success, invalid input, missing IDs, and unsupported methods.

Keep only one active implementation for a given URL. The commented-out employee classes in `api/views.py` are comparisons; uncommenting one also requires wiring its matching URL and avoiding duplicate routes with the router.

## Common terms

- **Endpoint** — a URL and method combination that performs an operation, such as `GET /api/v1/students/`.
- **Collection view** — works with a list of records, usually at `/things/`.
- **Detail view** — works with one record, usually at `/things/<pk>/`.
- **Queryset** — a lazy Django query for zero or more model records, for example `Employee.objects.all()`.
- **Serializer** — DRF component that converts/validates data between Python objects and API representations.
- **Mixin** — reusable class behavior that adds an operation such as list or create.
- **Router** — DRF component that creates URL patterns for a viewset.
- **`pk`** — primary key; the identifier Django uses to find one record.
