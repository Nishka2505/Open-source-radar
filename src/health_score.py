def calculate_health_score(days_since_push, merge_rate, stars):
    # recent activity: max 40 points
    if days_since_push <= 7:
        activity_points = 40
    elif days_since_push <= 30:
        activity_points = 30
    elif days_since_push <= 90:
        activity_points = 15
    else:
        activity_points = 0

    # how many closed pull requests actually got merged: max 40 points
    merge_points = merge_rate * 40

    # popularity: max 20 points
    if stars >= 1000:
        star_points = 20
    elif stars >= 100:
        star_points = 10
    else:
        star_points = 5

    return round(activity_points + merge_points + star_points, 1)