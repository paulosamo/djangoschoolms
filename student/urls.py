from django.urls import path

from student import views

urlpatterns = [
    path('', views.index, name='index'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile, name='profile'),
    path('timetable/', views.timetable, name='timetable'),
    path('subjects/', views.subjects, name='subjects'),
    path('results/', views.results, name='results'),
    path('fees/', views.fees, name='fees'),
    path('announcements/', views.announcements, name='announcements'),
]
