from django.urls import path, include
from . import views

# viewset
from rest_framework.routers import DefaultRouter
router = DefaultRouter()
router.register('employees', views.EmployeeViewset, basename='employeedirectories')


urlpatterns = [
    path('students/', views.studentsView),
    path('students/<int:pk>/', views.studentDetailView),


# apiview + mixin
    # path('employees/', views.EmployeeList.as_view(), name='employee-list'),
    # path('employees/<int:pk>/', views.EmployeeDetail.as_view(), name='employee-detail'), 

    path("",include(router.urls))
]



