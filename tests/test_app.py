def test_get_activities_returns_activity_details(client):
    # Arrange
    expected_activities = {
        "Chess Club",
        "Soccer Team",
        "Basketball Team",
        "Drama Club",
        "Art Club",
        "Science Club",
        "Debate Team",
        "Programming Class",
        "Gym Class",
    }

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    activities = response.json()
    assert set(activities) == expected_activities
    for details in activities.values():
        assert {"description", "schedule", "max_participants", "participants"} <= set(details)
        assert isinstance(details["participants"], list)


def test_root_redirects_to_activity_page(client):
    # Arrange
    expected_location = "/static/index.html"

    # Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == expected_location


def test_signup_adds_participant(client):
    # Arrange
    activity_path = "/activities/Chess%20Club/signup"
    email = "new-student@mergington.edu"

    # Act
    response = client.post(activity_path, params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Signed up {email} for Chess Club"
    participants = client.get("/activities").json()["Chess Club"]["participants"]
    assert email in participants


def test_signup_rejects_duplicate_participant(client):
    # Arrange
    activity_path = "/activities/Chess%20Club/signup"
    email = "michael@mergington.edu"

    # Act
    response = client.post(activity_path, params={"email": email})

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"


def test_signup_returns_not_found_for_unknown_activity(client):
    # Arrange
    activity_path = "/activities/Unknown%20Club/signup"

    # Act
    response = client.post(activity_path, params={"email": "student@mergington.edu"})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_requires_email(client):
    # Arrange
    activity_path = "/activities/Chess%20Club/signup"

    # Act
    response = client.post(activity_path)

    # Assert
    assert response.status_code == 422


def test_unregister_removes_only_requested_participant(client):
    # Arrange
    activity_path = "/activities/Chess%20Club/participants"
    email = "michael@mergington.edu"

    # Act
    response = client.delete(activity_path, params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Unregistered {email} from Chess Club"
    participants = client.get("/activities").json()["Chess Club"]["participants"]
    assert email not in participants
    assert "daniel@mergington.edu" in participants


def test_unregister_returns_not_found_for_unknown_activity(client):
    # Arrange
    activity_path = "/activities/Unknown%20Club/participants"

    # Act
    response = client.delete(activity_path, params={"email": "student@mergington.edu"})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_returns_not_found_for_unregistered_participant(client):
    # Arrange
    activity_path = "/activities/Chess%20Club/participants"
    email = "not-signed-up@mergington.edu"

    # Act
    response = client.delete(activity_path, params={"email": email})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"


def test_unregister_requires_email(client):
    # Arrange
    activity_path = "/activities/Chess%20Club/participants"

    # Act
    response = client.delete(activity_path)

    # Assert
    assert response.status_code == 422