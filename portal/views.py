import csv
from functools import wraps

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count, F
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import OpportunityForm
from .models import Application, Opportunity, SiteMetric


def role_required(required_role):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            user_role = getattr(request.user, 'role', None)
            if request.user.is_staff or user_role == required_role:
                return view_func(request, *args, **kwargs)
            raise PermissionDenied("You do not have access to this area.")

        return _wrapped

    return decorator


def home(request):
    today = timezone.localdate()
    opportunities = Opportunity.objects.filter(
        status='approved',
        closing_date__gte=today
    ).select_related('stakeholder')

    # Filter by category if provided
    category_filter = request.GET.get('category')
    if category_filter:
        opportunities = opportunities.filter(category=category_filter)

    counts = {
        'total': Opportunity.objects.filter(status='approved', closing_date__gte=today).count(),
        'jobs': Opportunity.objects.filter(status='approved', closing_date__gte=today, category='job').count(),
        'bursaries': Opportunity.objects.filter(status='approved', closing_date__gte=today, category='bursary').count(),
        'internships': Opportunity.objects.filter(status='approved', closing_date__gte=today, category='internship').count(),
        'learnerships': Opportunity.objects.filter(status='approved', closing_date__gte=today, category='learnership').count(),
    }

    User = get_user_model()
    user_counts = {
        'total': User.objects.count(),
        'youth': User.objects.filter(role='youth').count(),
        'stakeholders': User.objects.filter(role='stakeholder').count(),
    }

    metrics, _ = SiteMetric.objects.get_or_create(label='global')
    SiteMetric.objects.filter(label='global').update(total_visits=F('total_visits') + 1)
    if not request.session.get('counted_visit', False):
        SiteMetric.objects.filter(label='global').update(unique_visitors=F('unique_visitors') + 1)
        request.session['counted_visit'] = True
    metrics.refresh_from_db()

    spotlight = opportunities[:5]

    return render(
        request,
        'home.html',
        {
            'opportunities': opportunities,
            'counts': counts,
            'user_counts': user_counts,
            'metrics': metrics,
            'spotlight': spotlight,
            'category_filter': category_filter,
        },
    )


@login_required
def opportunity_detail(request, pk):
    opp = get_object_or_404(Opportunity, pk=pk)
    if opp.status != 'approved' and not (request.user.is_staff or opp.stakeholder == request.user):
        messages.warning(request, "This opportunity is not yet public.")
        return redirect('portal:home')

    applied = Application.objects.filter(user=request.user, opportunity=opp).exists()
    applications = None
    status_choices = None
    if request.user.is_authenticated and (request.user.is_staff or opp.stakeholder == request.user):
        applications = Application.objects.filter(opportunity=opp).select_related('user')
        status_choices = Application.STATUS_OPTIONS

    return render(
        request,
        'portal/opportunity_detail.html',
        {
            'opportunity': opp,
            'applied': applied,
            'applications': applications,
            'status_choices': status_choices,
        },
    )


@login_required
def apply_to_opportunity(request, pk):
    opp = get_object_or_404(Opportunity, pk=pk, status='approved')
    if getattr(request.user, 'role', None) != 'youth':
        messages.error(request, "Only youth accounts can apply for opportunities.")
        return redirect('portal:opportunity_detail', pk=pk)

    if not opp.is_open:
        messages.warning(request, "Applications for this opportunity have closed.")
        return redirect('portal:opportunity_detail', pk=pk)

    application, created = Application.objects.get_or_create(user=request.user, opportunity=opp)
    if created:
        messages.success(request, "Application submitted! Track your status from your dashboard.")
    else:
        messages.info(request, "You have already applied for this opportunity.")

    return redirect('portal:opportunity_detail', pk=pk)


@login_required
@role_required('stakeholder')
def opportunity_create(request):
    form = OpportunityForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        opportunity = form.save(commit=False)
        opportunity.stakeholder = request.user
        opportunity.status = 'pending'
        opportunity.save()
        messages.success(request, "Opportunity submitted for review. You will be notified once approved.")
        return redirect('portal:my_opportunities')

    return render(request, 'portal/opportunity_form.html', {'form': form, 'title': 'Post an opportunity'})


@login_required
@role_required('stakeholder')
def opportunity_update(request, pk):
    opportunity = get_object_or_404(Opportunity, pk=pk, stakeholder=request.user)
    form = OpportunityForm(request.POST or None, request.FILES or None, instance=opportunity)

    if request.method == 'POST' and form.is_valid():
        updated = form.save(commit=False)
        if opportunity.status == 'approved':
            updated.status = 'pending'  # require re-approval after edits
        updated.save()
        messages.success(request, "Opportunity updated. Awaiting reviewer confirmation.")
        return redirect('portal:my_opportunities')

    return render(request, 'portal/opportunity_form.html', {'form': form, 'title': 'Update opportunity'})


@login_required
@role_required('stakeholder')
def my_opportunities(request):
    opportunities = Opportunity.objects.filter(stakeholder=request.user).select_related('stakeholder')
    stats = opportunities.values('status').annotate(total=Count('id'))
    return render(
        request,
        'portal/my_opportunities.html',
        {
            'opportunities': opportunities,
            'stats': stats,
        },
    )


@staff_member_required
def review_opportunities(request):
    pending = Opportunity.objects.filter(status='pending').select_related('stakeholder')
    recent = Opportunity.objects.filter(status='approved').order_by('-created_at')[:5]
    return render(
        request,
        'portal/review_queue.html',
        {'pending': pending, 'recent': recent},
    )


@staff_member_required
def set_opportunity_status(request, pk, status):
    if status not in {'approved', 'declined'}:
        raise PermissionDenied("Unsupported status.")
    opportunity = get_object_or_404(Opportunity, pk=pk)
    opportunity.status = status
    opportunity.save(update_fields=['status'])
    messages.success(request, f"Opportunity '{opportunity.title}' marked as {status}.")
    return redirect('portal:review_queue')


@login_required
def update_application_status(request, pk):
    application = get_object_or_404(Application, pk=pk)
    if not (request.user.is_staff or application.opportunity.stakeholder == request.user):
        raise PermissionDenied("You cannot update this application.")

    status = request.POST.get('status')
    notes = request.POST.get('notes', '')
    valid_statuses = {choice[0] for choice in Application.STATUS_OPTIONS}
    if request.method == 'POST' and status in valid_statuses:
        application.status = status
        application.notes = notes
        application.save(update_fields=['status', 'notes'])
        messages.success(request, "Application status updated.")
    return redirect('portal:opportunity_detail', pk=application.opportunity.pk)


@staff_member_required
def export_opportunities_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="opportunities_report.csv"'
    writer = csv.writer(response)
    writer.writerow([
        'Title',
        'Category',
        'Status',
        'Closing Date',
        'Created At',
        'Stakeholder',
        'Slots',
        'Location',
        'Summary',
        'Contact Email',
        'Contact Phone',
    ])

    for opp in Opportunity.objects.all().select_related('stakeholder'):
        writer.writerow([
            opp.title,
            opp.get_category_display(),
            opp.get_status_display(),
            opp.closing_date,
            opp.created_at.strftime('%Y-%m-%d %H:%M'),
            opp.stakeholder.username,
            opp.slots,
            opp.location,
            opp.summary,
            opp.contact_email,
            opp.contact_phone,
        ])

    return response


@staff_member_required
def applications_report(request):
    status_filter = request.GET.get('status')
    category_filter = request.GET.get('category')

    applications = Application.objects.select_related('user', 'opportunity', 'opportunity__stakeholder')
    if status_filter:
        applications = applications.filter(status=status_filter)
    if category_filter:
        applications = applications.filter(opportunity__category=category_filter)

    summary = applications.values('status').annotate(total=Count('id')).order_by('status')

    return render(
        request,
        'portal/applications_report.html',
        {
            'applications': applications[:200],
            'status_filter': status_filter or '',
            'category_filter': category_filter or '',
            'summary': summary,
            'categories': Opportunity.CATEGORY_TYPES,
            'status_options': Application.STATUS_OPTIONS,
        },
    )


def sustainability_plan(request):
    return render(request, 'portal/sustainability.html')


def security_overview(request):
    return render(request, 'portal/security.html')
