from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.utils import timezone
from .models import Goal
from .forms import GoalForm


# ── Milestone helper ─────────────────────────────────────────────────────────

def check_milestones(goal, celebrate):
    """Check all milestones and append any newly hit ones to celebrate list."""
    p       = goal.auto_progress()
    elapsed = goal.days_elapsed()
    halfway = goal.halfway_day()
    goal.progress = p

    # Day-based
    if elapsed >= halfway and halfway > 0 and not goal.milestone_halfday:
        goal.milestone_halfday = True
        celebrate.append({'title': goal.title, 'level': 'halfday',
                          'day': halfway, 'total': goal.total_days})

    if elapsed >= goal.total_days and not goal.milestone_lastday:
        goal.milestone_lastday = True
        celebrate.append({'title': goal.title, 'level': 'lastday',
                          'day': goal.total_days, 'total': goal.total_days})

    # Percentage-based
    if p >= 100 and not goal.milestone_100:
        goal.milestone_100 = True
        goal.status = 'completed'
        celebrate.append({'title': goal.title, 'level': 100})
    elif p >= 75 and not goal.milestone_75:
        goal.milestone_75 = True
        celebrate.append({'title': goal.title, 'level': 75})
    elif p >= 50 and not goal.milestone_50:
        goal.milestone_50 = True
        celebrate.append({'title': goal.title, 'level': 50})
    elif p >= 25 and not goal.milestone_25:
        goal.milestone_25 = True
        celebrate.append({'title': goal.title, 'level': 25})

    # Streak-based
    s = goal.current_streak
    if s >= 30 and not goal.milestone_streak30:
        goal.milestone_streak30 = True
        celebrate.append({'title': goal.title, 'level': 'streak', 'streak': 30})
    elif s >= 14 and not goal.milestone_streak14:
        goal.milestone_streak14 = True
        celebrate.append({'title': goal.title, 'level': 'streak', 'streak': 14})
    elif s >= 7 and not goal.milestone_streak7:
        goal.milestone_streak7 = True
        celebrate.append({'title': goal.title, 'level': 'streak', 'streak': 7})
    elif s >= 3 and not goal.milestone_streak3:
        goal.milestone_streak3 = True
        celebrate.append({'title': goal.title, 'level': 'streak', 'streak': 3})

    goal.save()


# ── Views ────────────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    goals     = Goal.objects.filter(user=request.user).order_by('-created_at')
    total     = goals.count()
    completed = goals.filter(status='completed').count()
    in_prog   = goals.filter(status='in_progress').count()
    celebrate = []

    for goal in goals:
        check_milestones(goal, celebrate)

    return render(request, 'goals/dashboard.html', {
        'goals':       goals,
        'total':       total,
        'completed':   completed,
        'in_progress': in_prog,
        'celebrate':   celebrate,
    })


@login_required
def checkin(request, pk):
    """AJAX endpoint — user taps Check In Today."""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST only'}, status=405)

    goal      = get_object_or_404(Goal, pk=pk, user=request.user)
    today     = timezone.now().date()
    celebrate = []

    if goal.last_checkin == today:
        return JsonResponse({'already': True, 'streak': goal.current_streak})

    yesterday = today - timezone.timedelta(days=1)
    goal.current_streak = (goal.current_streak + 1) if goal.last_checkin == yesterday else 1

    if goal.current_streak > goal.longest_streak:
        goal.longest_streak = goal.current_streak

    goal.last_checkin = today
    check_milestones(goal, celebrate)

    return JsonResponse({
        'streak':    goal.current_streak,
        'longest':   goal.longest_streak,
        'celebrate': celebrate,
    })


@login_required
def add_goal(request):
    if request.method == 'POST':
        print("POST DATA:",request.POST)
        form = GoalForm(request.POST)
        if form.is_valid():
            goal        = form.save(commit=False)
            goal.user   = request.user
            goal.status = 'in_progress'
            goal.save()
            return redirect('dashboard')
    else:
        form = GoalForm()
    return render(request, 'goals/add_goal.html', {'form': form})


@login_required
def edit_goal(request, pk):
    goal = get_object_or_404(Goal, pk=pk, user=request.user)
    if request.method == 'POST':
        form = GoalForm(request.POST, instance=goal)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = GoalForm(instance=goal)
    return render(request, 'goals/add_goal.html', {'form': form, 'edit': True})


@login_required
def delete_goal(request, pk):
    goal = get_object_or_404(Goal, pk=pk, user=request.user)
    goal.delete()           # ← was missing before!
    return redirect('dashboard')


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})