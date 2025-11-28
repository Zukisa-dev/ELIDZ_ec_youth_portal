from django.urls import path

from . import views

app_name = 'portal'

urlpatterns = [
    path('', views.home, name='home'),
    path('opportunities/create/', views.opportunity_create, name='opportunity_create'),
    path('opportunities/mine/', views.my_opportunities, name='my_opportunities'),
    path('opportunities/<int:pk>/', views.opportunity_detail, name='opportunity_detail'),
    path('opportunities/<int:pk>/edit/', views.opportunity_update, name='opportunity_update'),
    path('opportunities/<int:pk>/apply/', views.apply_to_opportunity, name='apply'),
    path('approvals/', views.review_opportunities, name='review_queue'),
    path('approvals/<int:pk>/<str:status>/', views.set_opportunity_status, name='set_opportunity_status'),
    path('applications/<int:pk>/status/', views.update_application_status, name='application_status'),
    path('reports/opportunities.csv', views.export_opportunities_csv, name='export_opportunities'),
    path('reports/applications/', views.applications_report, name='applications_report'),
    path('sustainability/', views.sustainability_plan, name='sustainability'),
    path('security/', views.security_overview, name='security'),
]
