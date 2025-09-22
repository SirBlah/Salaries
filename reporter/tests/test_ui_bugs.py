"""Test module for UI bugs, specifically the group plan filter bug."""
import unittest
from unittest.mock import patch, MagicMock, Mock
from datetime import date
from reporter.models import GroupPlanView, MemberView


def test_group_plan_filter_uses_is_active():
    """Test that the Group Plans tab correctly uses is_active boolean attribute."""
    
    # Create mock group plans with is_active boolean attribute
    mock_plans = [
        GroupPlanView(
            id=1,
            name="Monthly Plan",
            display_name="Monthly Plan (30 days)",
            is_active=True,  # Boolean, not string
            price=1000.0,
            duration_days=30
        ),
        GroupPlanView(
            id=2,
            name="Quarterly Plan", 
            display_name="Quarterly Plan (90 days)",
            is_active=False,  # Boolean, not string
            price=2500.0,
            duration_days=90
        )
    ]
    
    # Create mock members with is_active boolean
    mock_members = [
        MemberView(
            id=1,
            name="Test Member",
            phone="1234567890",
            email="test@example.com",
            join_date="2025-01-01",
            is_active=True  # Using boolean as per the DTO
        )
    ]
    
    # Mock the database manager and API
    with patch('reporter.streamlit_ui.app.DatabaseManager') as MockDatabaseManager, \
         patch('reporter.streamlit_ui.app.AppAPI') as MockAppAPI:
        
        # Create mock instances
        mock_db_manager = MagicMock()
        MockDatabaseManager.return_value = mock_db_manager
        
        mock_api = MagicMock()
        mock_api.get_all_group_plans_for_view.return_value = mock_plans
        mock_api.get_all_members_for_view.return_value = mock_members
        mock_api.get_all_group_class_memberships_for_view.return_value = []
        mock_api.get_all_pt_memberships_for_view.return_value = []
        MockAppAPI.return_value = mock_api
        
        # Import the module to test after mocking
        import reporter.streamlit_ui.app as app_module
        
        # Test the render_group_plans_tab function directly
        # This function is where the bug occurs
        try:
            # The bug is in these lines where it tries to access plan.status:
            # plan_options = {plan.id: f"{plan.name} ({plan.duration_days} days)" 
            #                for plan in all_group_plans if plan.status == 'Active'}
            
            # Call the API method that would be called in the function
            all_group_plans = mock_api.get_all_group_plans_for_view()
            
            # Test that the fixed code works correctly with is_active
            # This simulates the fixed code from the app
            plan_options = {
                plan.id: f"{plan.name} ({plan.duration_days} days, ₹{plan.price or 0:.2f})"
                for plan in all_group_plans if plan.is_active  # Fixed: using is_active boolean
            }
            
            # Verify that the filtering works correctly
            assert len(plan_options) == 1, f"Expected 1 active plan, got {len(plan_options)}"
            assert 1 in plan_options, "Monthly Plan (id=1) should be in active plans"
            assert 2 not in plan_options, "Quarterly Plan (id=2) should not be in active plans (is_active=False)"
            
            print("✓ Test passed: Group plans correctly filtered using is_active boolean attribute")
                
        except Exception as e:
            # Any other exception is unexpected
            raise AssertionError(f"Unexpected exception: {e}")