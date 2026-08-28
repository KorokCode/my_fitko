from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class TodoItem(models.Model):
    title = models.CharField(max_length=200)
    completed = models.BooleanField(default=False)

class Exercise(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name
    
class Workout(models.Model):
    user_id = models.ForeignKey(User, on_delete=models.CASCADE)
    workout_id = models.IntegerField()
    workout_name = models.CharField(max_length=100, null=True)
    unique_exercise_id = models.PositiveIntegerField(unique=True, null=True)
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE)
    number_of_sets = models.IntegerField()
    weight = models.IntegerField()

class StartId(models.Model):
    user_id = models.ForeignKey(User, on_delete=models.CASCADE)
    start_id = models.IntegerField()

class Streak(models.Model):
    user_id = models.ForeignKey(User, on_delete=models.CASCADE)
    streak = models.IntegerField()
    today = models.CharField(max_length=100)


    
    