from django.urls import path
from . import views
from .views import QuestionUpdateView, QuestionDeleteView, upvote_comment 

app_name = 'edubase'

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),

    # CRUD Function
    path('questions/', views.QuestionListView.as_view(), name='question-lists'),
    path('questions/new/', views.QuestionCreateView.as_view(), name='question-create'),
    path('questions/<int:pk>/', views.QuestionDetailView.as_view(), name='question-detail'),
    path('questions/<int:pk>/edit/', QuestionUpdateView.as_view(), name='question-update'),
    path('questions/<int:pk>/delete/', QuestionDeleteView.as_view(), name='question-delete'),
    path('comment/<int:pk>/upvote/', upvote_comment, name='comment-upvote'),
    path('question/<int:pk>/report/', views.report_question, name='question-report'),
    path('question/<int:pk>/unreport/', views.unreport_question, name='question-unreport'),
]
