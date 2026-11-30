from datetime import datetime, timedelta
from copy import deepcopy
import math

DATE_FORMAT = "%Y-%m-%d"
DAYS_IN_WEEK = 7
MEAL_SLOTS = ("breakfast", "lunch", "dinner", "snack")
REQUIRED_MEAL_FIELDS = ("date", "mealSlot", "recipeId", "servings")

class MealPlanner:

    def __init__(self, recipe_manager=None):
        self.recipe_manager = recipe_manager
        self.meal_plans = {}
        self.next_plan_id = 1

    @staticmethod
    def _build_meal_record(meal_data: dict) -> dict:
        return {
            "date": meal_data["date"],
            "mealSlot": meal_data["mealSlot"],
            "recipe_id": meal_data["recipeId"],
            "servings": meal_data["servings"]
        }

    @staticmethod
    def _is_valid_meal_index(meals: list, meal_index: int) -> bool:
        return not (
            not isinstance(meal_index, int)
            or isinstance(meal_index, bool)
            or meal_index < 0
            or meal_index >= len(meals)
        )

    @staticmethod
    def _is_valid_servings(servings: object) -> bool:
        return (
            isinstance(servings, (int, float))
            and not isinstance(servings, bool)
            and math.isfinite(servings)
            and servings > 0
        )

    @staticmethod
    def _is_valid_recipe_id(recipe_id: object) -> bool:
        return (
            isinstance(recipe_id, int)
            and not isinstance(recipe_id, bool)
            and recipe_id > 0
        )

    @staticmethod
    def _parse_date(value: str) -> datetime | None:
        try:
            return datetime.strptime(value, DATE_FORMAT)
        except (ValueError, TypeError):
            return None

    # Contract M1: Maintain Weekly Meal Plans
    def create_meal_plan(self, week_start: str) -> int | None:

        # Check that the date is valid
        if self._parse_date(week_start) is None:
            return None

        # Assign an ID to the new meal plan
        plan_id = self.next_plan_id
        self.next_plan_id += 1

        # Create an empty weekly meal plan
        self.meal_plans[plan_id] = {
            "planId": plan_id,
            "weekStart": week_start,
            "meals": []
        }

        return plan_id

    # Contract M1: Retrieve a Weekly Meal Plan
    def get_meal_plan(self, plan_id: int) -> dict | None:

        # Check if the meal plan exists
        if plan_id not in self.meal_plans:
            return None

        return deepcopy(self.meal_plans[plan_id])

    # Contract M1: Retrieve All Weekly Meal Plans
    def get_all_meal_plans(self) -> list:

        return deepcopy(list(self.meal_plans.values()))

    # Contract M1: Delete a Weekly Meal Plan
    def delete_meal_plan(self, plan_id: int) -> bool:

        # Check if the meal plan exists
        if plan_id not in self.meal_plans:
            return False

        # Delete the meal plan
        del self.meal_plans[plan_id]

        return True

    # Contract M1: Validate Selected Recipes and Servings
    def validate_meal(self, meal_data: dict) -> bool:

        if not isinstance(meal_data, dict):
            return False

        # Check required fields
        for field in REQUIRED_MEAL_FIELDS:
            if field not in meal_data:
                return False

        # Check serving amount
        if not self._is_valid_servings(meal_data["servings"]):
            return False

        # Check meal slot
        if meal_data["mealSlot"] not in MEAL_SLOTS:
            return False

        # Check date
        if self._parse_date(meal_data["date"]) is None:
            return False

        # Check that the recipe ID is valid
        if not self._is_valid_recipe_id(meal_data["recipeId"]):
            return False

        # Check that the recipe manager exists
        if self.recipe_manager is None:
            return False

        # Check that the recipe exists
        if self.recipe_manager.get_recipe(meal_data["recipeId"]) is None:
            return False

        return True

    # Contract M1: Validate Meal Date
    def validate_meal_date(
        self, plan_id: int, meal_date: str
    ) -> bool:

        # Check if the meal plan exists
        if plan_id not in self.meal_plans:
            return False

        # Check that the meal date is valid
        week_start = self._parse_date(self.meal_plans[plan_id]["weekStart"])
        if week_start is None:
            return False

        date = self._parse_date(meal_date)
        if date is None:
            return False

        # Calculate the end of the week
        week_end = week_start + timedelta(days=DAYS_IN_WEEK)

        # Check that the meal belongs to the selected week
        return week_start <= date < week_end

    # Contract M1: Add a Meal to a Weekly Meal Plan
    def add_meal(
        self, plan_id: int, meal_data: dict
    ) -> bool:

        # Check if the meal plan exists
        if plan_id not in self.meal_plans:
            return False

        # Validate the meal information
        if not self.validate_meal(meal_data):
            return False

        # Check that the meal belongs to the selected week
        if not self.validate_meal_date(
            plan_id, meal_data["date"]
        ):
            return False

        # Convert recipeId to recipe_id for database compatibility
        meal = self._build_meal_record(meal_data)

        # Add the meal to the weekly plan
        self.meal_plans[plan_id]["meals"].append(meal)

        return True

    # Contract M1: Remove a Meal From a Weekly Meal Plan
    def remove_meal(
        self, plan_id: int, meal_index: int
    ) -> bool:

        # Check if the meal plan exists
        if plan_id not in self.meal_plans:
            return False

        meals = self.meal_plans[plan_id]["meals"]

        # Check that the meal index is valid
        if not self._is_valid_meal_index(meals, meal_index):
            return False

        # Remove the selected meal
        meals.pop(meal_index)

        return True

    # Contract M1: Update a Meal in a Weekly Meal Plan
    def update_meal(
        self,
        plan_id: int,
        meal_index: int,
        meal_data: dict
    ) -> bool:

        # Check if the meal plan exists
        if plan_id not in self.meal_plans:
            return False

        meals = self.meal_plans[plan_id]["meals"]

        # Check that the meal index is valid
        if not self._is_valid_meal_index(meals, meal_index):
            return False

        # Validate the updated meal information
        if not self.validate_meal(meal_data):
            return False

        # Check that the new date belongs to the selected week
        if not self.validate_meal_date(
            plan_id, meal_data["date"]
        ):
            return False

        # Convert recipeId to recipe_id
        updated_meal = self._build_meal_record(meal_data)

        # Update the selected meal
        meals[meal_index] = updated_meal

        return True

    # Contract M1: Retrieve Meals for a Specific Date
    def get_meals_by_date(
        self, plan_id: int, date: str
    ) -> list:

        # Check if the meal plan exists
        if plan_id not in self.meal_plans:
            return []

        # Check that the date is valid
        if self._parse_date(date) is None:
            return []

        # Retrieve meals scheduled for the selected date
        meals = self.meal_plans[plan_id]["meals"]

        matching_meals = [
            meal for meal in meals
            if meal["date"] == date
        ]

        return deepcopy(matching_meals)

    # Contract M1: Update a Weekly Meal Plan
    def update_meal_plan(
        self, plan_id: int, week_start: str
    ) -> bool:

        # Check if the meal plan exists
        if plan_id not in self.meal_plans:
            return False

        # Check that the new starting date is valid
        start_date = self._parse_date(week_start)
        if start_date is None:
            return False

        # Calculate the end of the new week
        week_end = start_date + timedelta(days=DAYS_IN_WEEK)

        # Check that existing meals fit within the new week
        meals = self.meal_plans[plan_id]["meals"]

        for meal in meals:
            meal_date = datetime.strptime(meal["date"], DATE_FORMAT)

            if not start_date <= meal_date < week_end:
                return False

        # Update the weekly meal plan
        self.meal_plans[plan_id]["weekStart"] = week_start

        return True