from django.shortcuts import render, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy, reverse
from django.db.models import Count, Q
from django.http import HttpResponseRedirect
from .models import Question, Comment
from .forms import QuestionForm, CommentForm

# Static pages
def home(request):
    return render(request, 'home.html')

def about(request):
    return render(request, 'about.html')

# Question List View with search and category filter
class QuestionListView(ListView):
    model = Question
    context_object_name = 'questions'
    template_name = 'questions.html'
    ordering = ['-created_at']

    def get_queryset(self):
        queryset = super().get_queryset()
        category = self.request.GET.get('category')
        search_query = self.request.GET.get('search')

        if category:
            queryset = queryset.filter(category=category)

        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) |
                Q(content__icontains=search_query)
            )

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['selected_category'] = self.request.GET.get('category', '')
        context['search_query'] = self.request.GET.get('search', '')
        context['categories'] = dict(Question.CATEGORY_CHOICES)
        return context

# Question Detail View with comment and upvote support
class QuestionDetailView(DetailView):
    model = Question

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment_form'] = CommentForm()
        context['sorted_comments'] = self.object.comment.all().annotate(
            upvote_count=Count('upvotes')
        ).order_by('-upvote_count', '-date_created')
        context['previous_url'] = self.request.META.get('HTTP_REFERER', reverse('edubase:question-lists'))
        return context


    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.question = self.object
            comment.name = request.user.username
            comment.save()
            return redirect('edubase:question-detail', pk=self.object.pk)
        context = self.get_context_data()
        context['comment_form'] = form
        return self.render_to_response(context)

# Question Create View
class QuestionCreateView(LoginRequiredMixin, CreateView):
    model = Question
    form_class = QuestionForm
    template_name = 'edubase/question_form.html'

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

# Question Update View
class QuestionUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Question
    form_class = QuestionForm
    template_name = 'edubase/question_form.html'

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

    def test_func(self):
        question = self.get_object()
        return self.request.user == question.user or self.request.user.is_staff

# Question Delete View
class QuestionDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Question
    template_name = 'edubase/question_confirm_delete.html'
    success_url = reverse_lazy('edubase:question-lists')

    def test_func(self):
        question = self.get_object()
        return self.request.user == question.user or self.request.user.is_staff

# Upvote Comment View
def upvote_comment(request, pk):
    comment = Comment.objects.get(pk=pk)
    if request.user.is_authenticated:
        if request.user in comment.upvotes.all():
            comment.upvotes.remove(request.user)
        else:
            comment.upvotes.add(request.user)
    return HttpResponseRedirect(reverse('edubase:question-detail', args=[comment.question.pk]))


# Report Question View
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from .models import Question

@login_required
def report_question(request, pk):
    question = get_object_or_404(Question, pk=pk)
    if request.user != question.user:
        question.is_reported = True
        question.save()
    return redirect('edubase:question-detail', pk=pk)

# Unreport Question View
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from edubase.models import Question

@login_required
def unreport_question(request, pk):
    if request.user.is_staff or request.user.is_superuser:
        question = get_object_or_404(Question, pk=pk)
        question.is_reported = False
        question.save()
    return redirect('edubase:question-detail', pk=pk)
