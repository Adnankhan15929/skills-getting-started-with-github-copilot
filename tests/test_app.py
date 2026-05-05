"""
FastAPI backend tests for Mergington High School Activities API

Tests follow the AAA (Arrange-Act-Assert) pattern:
- Arrange: Set up test conditions
- Act: Execute the function/endpoint being tested
- Assert: Verify the results
"""

import pytest
from fastapi.testclient import TestClient
from src.app import app

client = TestClient(app)


class TestGetActivities:
    """Tests for GET /activities endpoint"""

    def test_get_activities_returns_all_activities(self):
        """Arrange: No setup needed
           Act: Call GET /activities
           Assert: Should return 200 with all activities"""
        # Act
        response = client.get("/activities")

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
        assert "Chess Club" in data
        assert "Programming Class" in data
        assert "Gym Class" in data

    def test_get_activities_structure(self):
        """Arrange: No setup needed
           Act: Call GET /activities
           Assert: Each activity should have required fields"""
        # Act
        response = client.get("/activities")
        data = response.json()

        # Assert
        for activity_name, activity_data in data.items():
            assert "description" in activity_data
            assert "schedule" in activity_data
            assert "max_participants" in activity_data
            assert "participants" in activity_data
            assert isinstance(activity_data["participants"], list)

    def test_get_activities_participant_count(self):
        """Arrange: No setup needed
           Act: Call GET /activities
           Assert: Chess Club should have initial participants"""
        # Act
        response = client.get("/activities")
        data = response.json()

        # Assert
        assert len(data["Chess Club"]["participants"]) == 2
        assert "michael@mergington.edu" in data["Chess Club"]["participants"]
        assert "daniel@mergington.edu" in data["Chess Club"]["participants"]


class TestSignupForActivity:
    """Tests for POST /activities/{activity_name}/signup endpoint"""

    def test_signup_new_student(self):
        """Arrange: New student email
           Act: Send POST signup request
           Assert: Student should be added to activity"""
        # Arrange
        activity_name = "Programming Class"
        new_email = "newstudent@mergington.edu"

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": new_email}
        )

        # Assert
        assert response.status_code == 200
        assert "Signed up" in response.json()["message"]
        
        # Verify student was added
        activities = client.get("/activities").json()
        assert new_email in activities[activity_name]["participants"]

    def test_signup_duplicate_prevention(self):
        """Arrange: Already signed up student
           Act: Try to signup same student again
           Assert: Should return 400 error"""
        # Arrange
        activity_name = "Chess Club"
        existing_email = "michael@mergington.edu"

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": existing_email}
        )

        # Assert
        assert response.status_code == 400
        assert "already signed up" in response.json()["detail"]

    def test_signup_nonexistent_activity(self):
        """Arrange: Non-existent activity name
           Act: Try to signup for activity that doesn't exist
           Assert: Should return 404 error"""
        # Arrange
        activity_name = "Nonexistent Club"
        email = "student@mergington.edu"

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

    def test_signup_response_format(self):
        """Arrange: Valid signup request
           Act: Send signup request
           Assert: Response should have correct format"""
        # Arrange
        activity_name = "Art Workshop"
        email = "artist@mergington.edu"

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert activity_name in data["message"]
        assert email in data["message"]


class TestRemoveParticipant:
    """Tests for DELETE /activities/{activity_name}/participants/{email} endpoint"""

    def test_remove_existing_participant(self):
        """Arrange: Existing participant
           Act: Send DELETE request
           Assert: Participant should be removed"""
        # Arrange
        activity_name = "Drama Club"
        email = "jack@mergington.edu"

        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants/{email}"
        )

        # Assert
        assert response.status_code == 200
        assert "Removed" in response.json()["message"]

        # Verify participant was removed
        activities = client.get("/activities").json()
        assert email not in activities[activity_name]["participants"]

    def test_remove_nonexistent_participant(self):
        """Arrange: Non-existent participant
           Act: Try to remove participant that doesn't exist
           Assert: Should return 404 error"""
        # Arrange
        activity_name = "Debate Team"
        email = "nonexistent@mergington.edu"

        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants/{email}"
        )

        # Assert
        assert response.status_code == 404
        assert "Participant not found" in response.json()["detail"]

    def test_remove_from_nonexistent_activity(self):
        """Arrange: Non-existent activity
           Act: Try to remove participant from activity that doesn't exist
           Assert: Should return 404 error"""
        # Arrange
        activity_name = "Nonexistent Club"
        email = "student@mergington.edu"

        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants/{email}"
        )

        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

    def test_remove_response_format(self):
        """Arrange: Valid removal request
           Act: Send DELETE request
           Assert: Response should have correct format"""
        # Arrange
        activity_name = "Robotics Club"
        email = "ethan@mergington.edu"

        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants/{email}"
        )

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert activity_name in data["message"]
        assert email in data["message"]


class TestRootEndpoint:
    """Tests for GET / endpoint"""

    def test_root_redirects_to_static(self):
        """Arrange: No setup needed
           Act: Call GET /
           Assert: Should redirect to /static/index.html"""
        # Act
        response = client.get("/", follow_redirects=False)

        # Assert
        assert response.status_code == 307
        assert "/static/index.html" in response.headers["location"]


class TestIntegration:
    """Integration tests combining multiple operations"""

    def test_signup_and_remove_flow(self):
        """Arrange: New student
           Act: Sign up student, then remove them
           Assert: Both operations should succeed"""
        # Arrange
        activity_name = "Soccer Team"
        email = "integration@mergington.edu"

        # Act: Sign up
        signup_response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert signup
        assert signup_response.status_code == 200
        activities = client.get("/activities").json()
        assert email in activities[activity_name]["participants"]

        # Act: Remove
        remove_response = client.delete(
            f"/activities/{activity_name}/participants/{email}"
        )

        # Assert removal
        assert remove_response.status_code == 200
        activities = client.get("/activities").json()
        assert email not in activities[activity_name]["participants"]

    def test_multiple_signups_same_activity(self):
        """Arrange: Multiple new students
           Act: Sign up multiple students for same activity
           Assert: All students should be added"""
        # Arrange
        activity_name = "Basketball Club"
        emails = ["player1@mergington.edu", "player2@mergington.edu"]

        # Act
        for email in emails:
            response = client.post(
                f"/activities/{activity_name}/signup",
                params={"email": email}
            )
            assert response.status_code == 200

        # Assert
        activities = client.get("/activities").json()
        initial_count = 2
        assert len(activities[activity_name]["participants"]) == initial_count + len(emails)
        for email in emails:
            assert email in activities[activity_name]["participants"]
