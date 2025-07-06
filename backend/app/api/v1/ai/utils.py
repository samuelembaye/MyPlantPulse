def validate_column_values_ai_generated(exercise_dict: dict) -> dict:
    """Validate and normalize the values of the AI generated exercise.
    
    Mandatory fields cannot be None or empty strings.
    Optional fields will be set to None if empty.
    Returns normalized dictionary with proper values.
    Raises ValueError if mandatory fields are missing or empty.
    """
    # Define mandatory and optional fields
    mandatory_fields = {
        'title', 'type', 'body_part', 'level', 
        'description', 'main_muscle', 'instructions', 'reasoning'
    }
    
    optional_fields = {
        'equipment', 'secondary_muscles', 
        'baseline_reps', 'baseline_sets', 'baseline_weight',
        'baseline_duration', 'baseline_distance', 'reasoning'
    }
    
    # Initialize validated dictionary with None values
    validated_dict = {field: None for field in mandatory_fields | optional_fields}
    
    # Check for missing mandatory fields
    missing_fields = mandatory_fields - exercise_dict.keys()
    if missing_fields:
        raise ValueError(f"Missing mandatory fields: {missing_fields}")
    
    # Validate and normalize values
    for key, value in exercise_dict.items():
        # Convert empty strings or 'None' string to None
        if value in ('', 'None', None):
            if key in mandatory_fields:
                raise ValueError(f"Mandatory field '{key}' cannot be empty")
            validated_dict[key] = None
        else:
            # For numeric fields, try to convert to appropriate type
            if key in ('baseline_reps', 'baseline_sets', 'baseline_weight', 
                      'baseline_duration', 'baseline_distance'):
                try:
                    # Remove any non-numeric characters and convert to int
                    numeric_value = ''.join(c for c in str(value) if c.isdigit())
                    validated_dict[key] = int(numeric_value) if numeric_value else None
                except (ValueError, TypeError):
                    validated_dict[key] = None
            else:
                # For string fields, strip whitespace
                validated_dict[key] = str(value).strip()
    
    return validated_dict

def validate_column_values_ai_tailored(exercise_dict: dict) -> dict:
    """Validate and normalize the values of the AI tailored exercise.
    
    Mandatory fields cannot be None or empty strings.
    Returns normalized dictionary with proper values.
    Raises ValueError if mandatory fields are missing or empty.
    """
    # Define mandatory and optional fields
    mandatory_fields = {
        'changed_instructions','reasoning'
    }

    validated_dict = {field: None for field in mandatory_fields}

    missing_fields = mandatory_fields - exercise_dict.keys()
    if missing_fields:
        raise ValueError(f"Missing mandatory field:{missing_fields}")
    
    for key,value in exercise_dict.items():
        if value in ('','None',None):
            if key in mandatory_fields:
                raise ValueError(f"Mandatory field '{key}' cannot be empty")
        else:
            validated_dict[key] = str(value).strip()

    return validated_dict


    

