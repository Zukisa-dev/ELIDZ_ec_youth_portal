from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import redirect, render
from django.utils import timezone

from portal.models import Application, Opportunity, SiteMetric

from .forms import ProfileForm, RegisterForm


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome to the EC Youth Portal! Your profile is ready.")
            return redirect('accounts:dashboard')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def dashboard_view(request):
    user = request.user
    context = {'user_scope': 'youth'}
    User = get_user_model()

    if user.is_staff:
        metrics = SiteMetric.objects.first()
        location_breakdown = list(
            User.objects.exclude(location__isnull=True)
            .exclude(location__exact='')
            .values('location')
            .annotate(total=Count('id'))
            .order_by('-total')[:6]
        )
        context.update({
            'user_scope': 'admin',
            'total_users': User.objects.count(),
            'youth_count': User.objects.filter(role='youth').count(),
            'stakeholder_count': User.objects.filter(role='stakeholder').count(),
            'recent_signups': User.objects.order_by('-date_joined')[:5],
            'open_opportunities': Opportunity.objects.filter(
                status='approved',
                closing_date__gte=timezone.localdate()
            ).count(),
            'applications_summary': Application.objects.values('status').annotate(total=Count('id')),
            'metrics': metrics,
            'location_breakdown': location_breakdown,
            'location_labels': [row['location'] for row in location_breakdown],
            'location_totals': [row['total'] for row in location_breakdown],
            'active_users_week': User.objects.filter(last_login__gte=timezone.now() - timedelta(days=7)).count(),
            'never_logged_in': User.objects.filter(last_login__isnull=True).count(),
            'recent_logins': User.objects.filter(last_login__isnull=False).order_by('-last_login')[:5],
        })
        return render(request, 'accounts/dashboard.html', context)

    if user.role == 'stakeholder':
        opportunities = Opportunity.objects.filter(stakeholder=user).annotate(
            pending_applications=Count('application', filter=Q(application__status='pending'), distinct=True),
            approved_applications=Count('application', filter=Q(application__status='approved'), distinct=True),
            rejected_applications=Count('application', filter=Q(application__status='rejected'), distinct=True),
        )
        applications = Application.objects.filter(opportunity__stakeholder=user)
        context.update({
            'user_scope': 'stakeholder',
            'opportunities': opportunities,
            'pending_opportunities': opportunities.filter(status='pending'),
            'applications': applications.select_related('user', 'opportunity')[:10],
            'applications_summary': applications.values('status').annotate(total=Count('id')),
            'waiting_decisions': applications.filter(status='pending').count(),
        })
        return render(request, 'accounts/dashboard.html', context)

    applications = Application.objects.filter(user=user).select_related('opportunity')
    status_counts = {
        'pending': applications.filter(status='pending').count(),
        'approved': applications.filter(status='approved').count(),
        'rejected': applications.filter(status='rejected').count(),
    }
    open_opportunities = Opportunity.objects.filter(
        status='approved',
        closing_date__gte=timezone.localdate()
    )
    applied_ids = applications.values_list('opportunity_id', flat=True)
    recommended_queryset = open_opportunities.exclude(id__in=applied_ids)
    last_application = applications.order_by('-applied_at').first()
    if user.location:
        filtered = recommended_queryset.filter(location__icontains=user.location)
        if filtered.exists():
            recommended_queryset = filtered
    elif last_application:
        filtered = recommended_queryset.filter(category=last_application.opportunity.category)
        if filtered.exists():
            recommended_queryset = filtered
    recommended = list(recommended_queryset[:3])

    context.update({
        'applications': applications,
        'status_counts': status_counts,
        'unapplied_count': open_opportunities.exclude(id__in=applied_ids).count(),
        'recommended': recommended,
    })
    return render(request, 'accounts/dashboard.html', context)


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect('accounts:profile')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})
