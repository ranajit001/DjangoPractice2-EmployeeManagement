from django.shortcuts import render,get_object_or_404
from students.models import Student
from employees.models import Employee
from django.http import JsonResponse
from rest_framework.response import Response
# Create your views here.

from .serializers import StudentSerializer,EmployeeSerializer
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.views import APIView
from django.http import Http404








# def studentsView(request):
#         students = Student.objects.all()
#         students_list = list(students.values())
#         return JsonResponse(students_list,safe=False)

@api_view(['GET','POST'])
def studentsView(request):
        if request.method == "GET":
            students = Student.objects.all()
            serializer = StudentSerializer(students,many = True)
            return Response(serializer.data,status=status.HTTP_200_OK)
        
        elif request.method == 'POST':
            serializer = StudentSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



@api_view(['GET', 'PUT','PATCH', 'DELETE'])
def studentDetailView(request, pk):
    try:
        student = Student.objects.get(pk=pk)
    except Student.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'GET':
        serializer = StudentSerializer(student)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    elif request.method == 'PUT':
        serializer = StudentSerializer(student, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
    elif request.method == 'PATCH':
        serializer = StudentSerializer(student, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        student.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)





# class EmployeeList(APIView):
#     def get_object(self, pk):
#         try:
#             return Employee.objects.get(pk=pk)
#         except Employee.DoesNotExist:
#             raise Http404
#     def get(self,request,pk):
#         employees = Employee.objects.all()
#         if pk:
#             emp = self.get_object(pk)
#             serializer = EmployeeSerializer(emp)
#             return Response(serializer.data)
#         else:
#             serializer = EmployeeSerializer(employees,many=True)
#             return Response(serializer.data)
        
#     def post(self, request):
#         serializer = EmployeeSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_201_CREATED)

#     def put(self, request, pk):
#         employee = self.get_object(pk)
#         serializer = EmployeeSerializer(employee, data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status.HTTP_400_BAD_REQUEST)
    
#     def delete(self, request, pk):
#         employee = self.get_object(pk)
#         employee.delete()
#         return Response(status=status.HTTP_204_NO_CONTENT)


# -----------------------------------------------------------------------------------------------------------------------------------------


from rest_framework import mixins
from rest_framework import generics
from rest_framework import viewsets

# class EmployeeList(mixins.ListModelMixin,mixins.
#                         CreateModelMixin,
#                         generics.GenericAPIView):
#     queryset = Employee.objects.all()
#     serializer_class = EmployeeSerializer

#     def get(self,request):
#         return self.list(request)
#     def post (self,request):
#         return self.create(request)



# class EmployeeDetail(mixins.RetrieveModelMixin,
#                         mixins.UpdateModelMixin,mixins.DestroyModelMixin,generics.GenericAPIView):
#     queryset = Employee.objects.all()
#     serializer_class = EmployeeSerializer


#     def get(self,request,pk):
#         return self.retrieve(request,pk)
    
#     def put(self, request, pk):
#         return self.update(request, pk)
    
#     def patch(self, request, pk):
#         return self.partial_update(request, pk)
    
#     def delete(self, request, pk):
#         return self.destroy(request, pk)


# GenericAPIView provides methods and attributes such as:
# Method / attribute	Purpose
# get_queryset()	Returns queryset
# get_object()	Retrieves a single object
# get_serializer()	Creates serializer
# get_serializer_class()	Returns serializer class
# filter_queryset()	Applies configured filters
# paginate_queryset()	Applies pagination
# get_paginated_response()	Returns paginated response
# queryset	Defines the base queryset
# serializer_class	Defines the serializer

# ////////////////////////////////////

# from rest_framework import generics, mixins
# from .models import Employee
# from .serializers import EmployeeSerializer

# COMBINED SINGLE PLUS LISST#######################################
# class EmployeeAPIView(
#     mixins.ListModelMixin,
#     mixins.CreateModelMixin,
#     mixins.RetrieveModelMixin,
#     mixins.UpdateModelMixin,
#     mixins.DestroyModelMixin,
#     generics.GenericAPIView
# ):
#     queryset = Employee.objects.all()
#     serializer_class = EmployeeSerializer

#     def get(self, request, *args, **kwargs):
#         if 'pk' in kwargs:
#             return self.retrieve(request, *args, **kwargs)
#         return self.list(request, *args, **kwargs)

#     def post(self, request, *args, **kwargs):
#         return self.create(request, *args, **kwargs)

#     def put(self, request, *args, **kwargs):
#         return self.update(request, *args, **kwargs)

#     def patch(self, request, *args, **kwargs):
#         return self.partial_update(request, *args, **kwargs)

#     def delete(self, request, *args, **kwargs):
#         return self.destroy(request, *args, **kwargs)




# -----------------------------------------------------------------------------------------------------------------


# # Generics
# class EmployeeList(generics.ListCreateAPIView):
#     queryset = Employee.objects.all()
#     serializer_class = EmployeeSerializer

# # generics.ListAPIView,
# # generics.CreateAPIView,
# # generics.UpdateAPIView,
# # generics.DestroyAPIView,
# # generics.RetrieveUpdateDestroyAPIView
# # adn more

# class EmployeeDetail(generics.RetrieveUpdateDestroyAPIView):
#     queryset = Employee.objects.all()
#     serializer_class = EmployeeSerializer
#     lookup_field = 'pk'

# --------------------------------------------------------------------





'''
Viewsets:
    1. viewset.Viewset = > need to write list() create() retrive() update() delete() MANUALLY.
    2. viewsets.ModelViewsets = > takes only queryset serialzier_class and provide both pk adn non pk based methods no manuall work.

## But we nned to write the :
from rest_framework.routers import DefaultRouter
router = DefaultRouter()
router.register('employees', views.EmployeeViewset, basename='employeedirectories')
then as taslt for single time do : path("",include(router.urls))
'''

# class EmployeeViewset(viewsets.ViewSet):
#     def list(self, request):
#         queryset = Employee.objects.all()
#         serializer = EmployeeSerializer(queryset, many=True)
#         return Response(serializer.data)
    
#     def create(self, request):
#         serializer = EmployeeSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         return Response(serializer.errors)
    
#     def retrieve(self, request, pk=None):
#         # queryset = Employee.objects.all()
#         employee = get_object_or_404(Employee, pk=pk)
#         serializer = EmployeeSerializer(employee)
#         return Response(serializer.data)
    
#     def update(self, request, pk=None):
#         employee = get_object_or_404(Employee, pk=pk)
#         serializer = EmployeeSerializer(employee, data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         return Response(serializer.errors)
    
#     def delete(self, request, pk=None):
#         employee = get_object_or_404(Employee, pk=pk)
#         employee.delete()
#         return Response(status=status.HTTP_204_NO_CONTENT)



    #  viewsets.ModelViewsets

class EmployeeViewset(viewsets.ModelViewSet):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer


    
# from django.urls import path, include
# from rest_framework.routers import DefaultRouter
# from .views import PropertyViewSet

# router = DefaultRouter()
# router.register(r'properties', PropertyViewSet, basename='property')

# urlpatterns = [
#     path('', include(router.urls)),
# ]