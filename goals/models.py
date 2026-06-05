from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

class Goal(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='goals',
        null=True,
        blank=True
    )
    CATEGORY_CHOICES = [
        ('health',   '💪 Health'),
        ('career',   '🚀 Career'),
        ('learning', '📚 Learning'),
        ('finance',  '💰 Finance'),
        ('personal', '✨ Personal'),
        ('fitness',  '🏋️ Fitness'),
        ('creative', '🎨 Creative'),
    ]
    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed',   'Completed'),
    ]

    title       = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category    = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='personal')
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_started')
    progress    = models.IntegerField(default=0)
    total_days  = models.PositiveIntegerField(default=30)
    start_date  = models.DateField(default=timezone.localdate)
    created_at  = models.DateTimeField(auto_now_add=True)

    # Streak tracking
    last_checkin   = models.DateField(null=True, blank=True)
    current_streak = models.IntegerField(default=0)
    longest_streak = models.IntegerField(default=0)

    # % milestones
    milestone_25  = models.BooleanField(default=False)
    milestone_50  = models.BooleanField(default=False)
    milestone_75  = models.BooleanField(default=False)
    milestone_100 = models.BooleanField(default=False)

    # Day-based milestones
    milestone_halfday = models.BooleanField(default=False)
    milestone_lastday = models.BooleanField(default=False)

    # Streak milestones
    milestone_streak3  = models.BooleanField(default=False)
    milestone_streak7  = models.BooleanField(default=False)
    milestone_streak14 = models.BooleanField(default=False)
    milestone_streak30 = models.BooleanField(default=False)

    def days_elapsed(self):
        # +1 so start_date counts as Day 1
        return max(1, (timezone.now().date() - self.start_date).days + 1)

    def days_remaining(self):
        return max(0, self.total_days - self.days_elapsed())

    def halfway_day(self):
        return self.total_days // 2

    def auto_progress(self):
        elapsed = self.days_elapsed()
        return min(100, int((elapsed / self.total_days) * 100)) if self.total_days else 0

    def checkin_today(self):
        return self.last_checkin == timezone.now().date()

    def __str__(self):
        return self.titleS