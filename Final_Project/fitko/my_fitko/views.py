from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.utils.datastructures import MultiValueDictKeyError
from django.utils import timezone
from datetime import timedelta

from .models import Exercise, Workout, StartId, Streak

def login_in(request):
    if request.method == "GET":
        return render(request, "login.html")
    else:
        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect("add_exercise")

    return render(request, "login.html")

def register(request):
    if request.method == "GET":
        return render(request, "register.html")
    else:
        username = request.POST["username"]
        password = request.POST["password"]
        repeat_password = request.POST["repeat_password"]

        if not username or not password or not repeat_password: 
            return render(request, "register.html")
        
        error = {
            "not_match": "Passwords dont match",
        }
        
        if password != repeat_password:
            return render(request, "register.html", error)
        
        error = {
            "small_password": "Password is small",
        }
        
        if len(password) < 8:
            print("chyba")
            return render(request, "register.html", error)

        error = {
            "special_characters": "You have no special characters",
        }
        
        special_character = False
        for letter in password:
            if letter in {"!", "@", "?", "#", "$", "%", "^", "&"}:
                special_character = True
                break
        
        if not special_character:
            print("Special character chyba")
            return render(request, "register.html", error)
        
        new_user = User.objects.create_user(
            username=username,
            password=password,
        )

        Streak.objects.create(
            user_id = new_user,
            streak = 0,
            today = timezone.localdate() - timedelta(days=1),
        )

        StartId.objects.create(
            user_id = new_user,
            start_id = 1,
        )
        return redirect("login")
    
@login_required
def home(request):
    if request.method == "GET":
        return render(request, "home.html")
    
@login_required
def add_exercise(request):
    if request.method == "GET":
        return render(request, "add_exercise.html")
    else:
        exercise_name = request.POST["add_exercise"]

        if not exercise_name:
            return render(request, "add_exercise.html")

        Exercise.objects.create(
            user=request.user,
            name=exercise_name
        )
        
        return render(request, "add_exercise.html")


@login_required
def while_exercise(request):

    if request.method == "GET":
        workout_id = StartId.objects.get(user_id = request.user)
        workout_id = workout_id.start_id

        workout = Workout.objects.filter(workout_id = workout_id, user_id_id = request.user) #vyhladam len tie workouty ktore som nesavol, resp. ktore mam v terajsom workoute
        exercises = Exercise.objects.filter(user = request.user)

        return render(request, "while_exercise.html", {"exercises":exercises, "workouts": workout})
    
    elif request.method == "POST":
        action = request.POST.get("action")
        
        if action == "submit":
            workout_id = StartId.objects.get(user_id = request.user) #to je automaticke id
            workout_id = workout_id.start_id

            workout_name = "Workout #" + str(workout_id)

            workout = Workout.objects.filter(workout_id = workout_id, user_id_id = request.user) 
            exercises = Exercise.objects.filter(user = request.user)

            try:
                exercise_id = request.POST["exercise"]
                number_of_sets = request.POST["number_of_sets"]
                weight = request.POST["weight"]
            except (ValueError, MultiValueDictKeyError):
                return render(request, "while_exercise.html", {"exercises": exercises, "workouts": workout})

            if not number_of_sets.isalnum():
                return render(request, "while_exercise.html", {"exercises": exercises, "workouts": workout})
            if not weight:
                weight = "0"
            
            exercise = Exercise.objects.get(id=exercise_id)

            exercise_id_unique = Workout.objects.order_by("-unique_exercise_id").first() # uei = unique exercise id
            exercise_id_unique = exercise_id_unique.unique_exercise_id
            exercise_id_unique += 1

            Workout.objects.create(
                user_id=request.user,
                workout_id=workout_id,
                workout_name=workout_name,
                unique_exercise_id=exercise_id_unique,
                exercise=exercise,
                number_of_sets=number_of_sets,
                weight=weight,
            )

            return render(request, "while_exercise.html", {"exercises": exercises, "workouts": workout})
        
        elif action == "save":
            exercises = Exercise.objects.filter(user = request.user)

            workout_id = StartId.objects.get(user_id=request.user) #to je automaticke id
            workout_id = workout_id.start_id
            workout = Workout.objects.filter(workout_id = workout_id)

            if not workout:
                print("Nenavysuje")
                return render(request, "while_exercise.html", {"exercises": exercises})

            workout_id = StartId.objects.get(user_id = request.user)
            workout_id.start_id += 1
            workout_id.save()

            today = str(timezone.localdate())
            streaks = Streak.objects.get(user_id_id = request.user)
            check_today = streaks.today 

            if check_today != today:
                streaks.streak += 1
                streaks.today = today
                streaks.save()             
            else:
                return render(request, "while_exercise.html", {"exercises": exercises})
            
        elif action == "edit":
            unique_exercise_id = request.POST.get("unique_exercise_id")
            workouts = Workout.objects.get(unique_exercise_id=unique_exercise_id)
            return render(request, "while_exercise_edit.html", {"workouts": workouts})

        elif action == "submit_changes":
            number_of_sets = request.POST.get("number_of_sets")
            weight = request.POST.get("weight")
            unique_exercise_id = request.POST.get("unique_exercise_id")

            workouts = Workout.objects.get(unique_exercise_id=unique_exercise_id)

            workouts.number_of_sets = number_of_sets
            workouts.weight = weight

            workouts.save()

            return redirect("while_exercise")

        return render(request, "while_exercise.html")
    
@login_required
def profile(request):
    if request.method == "GET":
        return render(request, "profile.html")

@login_required
def streak(request):
    if request.method == "GET":
        streaks = Streak.objects.get(user_id_id = request.user)
        return render(request, "streak.html", {"streaks" : streaks})

@login_required
def logout_view(request):
    logout(request)
    return redirect("login")

@login_required
def history(request):
    try:
        edit = request.POST["edit"]
        edit = str(edit)
    except:
        edit = None

    try:
        action = request.POST["action"]
        action = str(action)
    except:
        action = None

    try:
        change_name = request.POST["change_name"]
        change_name = str(change_name)
    except:
        change_name = None

    try:
        new_name = request.POST["new_name"]
        new_name = str(new_name)
        old_name = request.POST["old_name"]
    except:
        new_name = None
        old_name = None


    if request.method == "GET":
        workouts = Workout.objects.filter(user_id = request.user)

        workouts_list = []
        workout_names = []
        for workout in workouts:
            if workout.workout_id not in workouts_list:
                workout_names.append(workout.workout_name)
                workouts_list.append(workout.workout_id)
            
        workout_lists = zip(workouts_list, workout_names)
        return render(request, "history.html", {"workout_lists": workout_lists})
    
    elif request.method == "POST" and edit == None and action == None and change_name == None and new_name == None:
        id_workout = request.POST["workout_id"]
        workouts = Workout.objects.filter(user_id = request.user, workout_id = id_workout)

        id_workout = int(id_workout)
        for workout in workouts:
            if workout.workout_id == id_workout:
                wname = workout.workout_name
                break
        return render(request, "history_workouts.html", {"workouts": workouts, "wname": wname})

    elif request.method == "POST" and edit == "edit" and action == None and change_name == None:
        wid = request.POST["unique_exercise_id"]

        workouts = Workout.objects.get(unique_exercise_id=wid)

        return render(request, "while_exercise_edit.html", {"workouts": workouts})

    elif request.method == "POST" and action == "submit_changes" and change_name == None:
        number_of_sets = request.POST.get("number_of_sets")
        weight = request.POST.get("weight")
        unique_exercise_id = request.POST.get("unique_exercise_id")

        workouts = Workout.objects.get(unique_exercise_id=unique_exercise_id)

        workouts.number_of_sets = number_of_sets
        workouts.weight = weight

        workouts.save()

        exercise_id_unique = request.POST["unique_exercise_id"]
        workouts = Workout.objects.get(unique_exercise_id=exercise_id_unique)
        workout_id = workouts.workout_id
        wname = str(workouts.workout_name)
        workouts = Workout.objects.filter(user_id_id = request.user, workout_id=workout_id)
        return render(request, "history_workouts.html", {"workouts": workouts, "wname": wname})

    elif request.method == "POST" and change_name != None and new_name == None:
        workouts = Workout.objects.filter(user_id = request.user, workout_name = change_name)

        for workout in workouts:
            wid = workout.unique_exercise_id
            print("1")
            break

        print(wid)

        return render(request, "history_change_name.html", {"wid": wid})

    elif request.method == "POST" and new_name != None:
        print("Posledny")
        print(new_name)
        print(old_name)
        workouts = Workout.objects.filter(user_id = request.user, unique_exercise_id = old_name)

        for workout in workouts:
            workout.workout_name = new_name
            workout.save()

        return render(request, "home.html")
    
@login_required
def my_fitko_settings(request):
    return render(request, "settings.html")