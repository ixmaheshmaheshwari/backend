from schemas.admin_schemas import IXProcessConfigurationIn
from sqlalchemy.orm import Session
from fastapi import HTTPException
from managers import queries, raw_queries
from models import admin_models

# --- Controller Functions ---


def list_processes(db: Session):
    """
    Fetch a list of all process configurations (without nested steps).
    """
    # TODO: Implement actual DB logic to fetch all IXProcessConfiguration records
    result = queries.fetchAll(db, admin_models.IXProcessConfiguration)
    return result


def get_process_by_id(db: Session, process_id: str):
    """
    Fetch process configuration and all nested steps, actions, rules, and roles by process ID.
    Output includes primary keys for each table/section.
    """

    # Fetch the main process configuration
    process_list = queries.fetchWithConditions(
        db,
        admin_models.IXProcessConfiguration,
        None,
        (admin_models.IXProcessConfiguration.ID == process_id)
    )
    if not process_list or (isinstance(process_list, list) and not process_list):
        raise HTTPException(status_code=404, detail="Process not found")
    process = process_list[0] if isinstance(process_list, list) else process_list

    # Fetch steps for this process
    steps = queries.fetchWithConditions(
        db,
        admin_models.IXProcessSteps,
        None,
        (admin_models.IXProcessSteps.PROCESS_CONFIG_ID == process_id)
    )

    process_steps = []
    for step in steps:
        step_id = step["id"]

        # Fetch actions for this step
        actions = queries.fetchWithConditions(
            db,
            admin_models.IXProcessStepActions,
            None,
            (admin_models.IXProcessStepActions.PROCESS_STEP_ID == step_id)
        )

        # Fetch rules for this step
        rules = queries.fetchWithConditions(
            db,
            admin_models.IXProcessStepRules,
            None,
            (admin_models.IXProcessStepRules.PROCESS_STEP_ID == step_id)
        )

        process_rules = []
        for rule in rules:
            rule_id = rule["id"]

            # Fetch rule list for this rule
            rule_list = queries.fetchWithConditions(
                db,
                admin_models.IXProcessRuleList,
                None,
                (admin_models.IXProcessRuleList.STEP_RULE_ID == rule_id)
            )

            # Fetch roles for this rule
            roles = queries.fetchWithConditions(
                db,
                admin_models.IXProcessStepRoles,
                None,
                (admin_models.IXProcessStepRoles.STEP_RULE_ID == rule_id)
            )

            rule["rules"] = rule_list
            rule["roles"] = roles
            process_rules.append(rule)

        step["processAction"] = actions
        step["processRules"] = process_rules
        process_steps.append(step)

    # Build the final response
    process["processSteps"] = process_steps
    return process



def add_process(db: Session, process_data: admin_models.IXProcessConfiguration, user: str):
    """
    Add a new process configuration with nested steps, actions, rules, and roles.
    """
    from datetime import datetime
    now = datetime.now()
    # 1. Add process configuration
    process_id= queries.getMaxNVarCharId(db, admin_models.IXProcessConfiguration, "ID", "PCONF-")
    process_id = f"PCONF-{process_id}"
    process_payload = {
        "id": process_id,
        "name": process_data.name,
        "processId": process_data.processId,
        "category": process_data.category,
        "createdOn": now,
        "createdBy": user,
        "updatedOn": now,
        "updatedBy": user,
    }
    process_result = queries.createSingleEntry(db, process_payload, admin_models.IXProcessConfiguration, auto_commit=False)
    # process_id = process_result["id"]


    new_step_id= queries.getMaxNVarCharId(db, admin_models.IXProcessSteps, "ID", "PSTEP-")
    new_action_id= queries.getMaxNVarCharId(db, admin_models.IXProcessStepActions, "ID", "PSACT-")
    new_rule_id= queries.getMaxNVarCharId(db, admin_models.IXProcessStepRules, "ID", "PSRULE-")
    new_rule_list_id= queries.getMaxNVarCharId(db, admin_models.IXProcessRuleList, "ID", "PSRLIST-")
    new_role_id= queries.getMaxNVarCharId(db, admin_models.IXProcessStepRoles, "ID", "PSROLE-")
    # 2. Add steps
    for step in process_data.processSteps or []:
        step_payload = {
            "id": f"PSTEP-{new_step_id}",
            "processConfigId": process_id,
            "taskName": step.taskName,
            "orderId": step.orderId,
            "condition": step.condition,
            "isParallel": step.isParallel,
            "slaDays": step.slaDays,
        }
        new_step_id +=1
        step_result = queries.createSingleEntry(db, step_payload, admin_models.IXProcessSteps, auto_commit=False)
        step_id = step_result["id"]
        # 3. Add actions for this step
        if step.processAction:
            actions_payload = []
            for action in step.processAction:
                actions_payload.append({
                    "id": f"PSACT-{new_action_id}",
                    "processStepId": step_id,
                    "action": action.action,
                    "button": action.button,
                    "requestStatus": action.requestStatus,
                    "processStatus": action.processStatus,
                    "notificationId": action.emailNotification,
                    "smsId": action.smsNotification,
                })
                new_action_id +=1
            queries.createMultipleEntries(db, actions_payload, admin_models.IXProcessStepActions, auto_commit=False)

        # 4. Add rules for this step
        if step.processRules:
            for rule in step.processRules:
                rule_payload = {
                    "id": f"PSRULE-{new_rule_id}",
                    "processStepId": step_id,
                    "name": rule.name,
                }
                new_rule_id +=1
                rule_result = queries.createSingleEntry(db, rule_payload, admin_models.IXProcessStepRules, auto_commit=False)
                rule_id = rule_result["id"]

                # 5. Add rule list for this rule
                if rule.rules:
                    rules_payload = []
                    for rule_item in rule.rules:
                        rules_payload.append({
                            "id": f"PSRLIST-{new_rule_list_id}",
                            "stepRuleId": rule_id,
                            "keyName": rule_item.key,
                            "operator": rule_item.operator,
                            "value": rule_item.value,
                            "andOr": rule_item.andOr,
                        })
                        new_rule_list_id +=1
                    queries.createMultipleEntries(db, rules_payload, admin_models.IXProcessRuleList, auto_commit=False)

                # 6. Add roles for this rule
                if rule.roles:
                    roles_payload = []
                    for role in rule.roles:
                        roles_payload.append({
                            "id": f"PSROLE-{new_role_id}",
                            "stepRuleId": rule_id,
                            "userType": role.userType,
                            "roleId": role.roleId,
                        })
                        new_role_id +=1
                    queries.createMultipleEntries(db, roles_payload, admin_models.IXProcessStepRoles, auto_commit=False)

    db.commit()
    
    return {"status": True, "id": process_id}


def update_process(db: Session, process_id: str, process_data: admin_models.IXProcessConfiguration, user: str):
    """
    Update an existing process configuration and its nested structure.
    This will delete all old steps/actions/rules/roles and recreate them.
    """
    from datetime import datetime

    # Update main process fields
    process = db.query(admin_models.IXProcessConfiguration).filter(admin_models.IXProcessConfiguration.ID == process_id).first()
    process.NAME = process_data.name
    process.PROCESS_ID = process_data.processId
    process.CATEGORY = process_data.category
    process.UPDATED_ON = datetime.now()
    process.UPDATED_BY = user

    # Delete all children (steps, actions, rules, rule lists, roles)
    step_objs = db.query(admin_models.IXProcessSteps).filter(admin_models.IXProcessSteps.PROCESS_CONFIG_ID == process_id).all()
    step_ids = [s.ID for s in step_objs]
    if step_ids:
        # Delete actions
        db.query(admin_models.IXProcessStepActions).filter(admin_models.IXProcessStepActions.PROCESS_STEP_ID.in_(step_ids)).delete(synchronize_session=False)
        # Get all rule ids
        rule_objs = db.query(admin_models.IXProcessStepRules).filter(admin_models.IXProcessStepRules.PROCESS_STEP_ID.in_(step_ids)).all()
        rule_ids = [r.ID for r in rule_objs]
        if rule_ids:
            db.query(admin_models.IXProcessRuleList).filter(admin_models.IXProcessRuleList.STEP_RULE_ID.in_(rule_ids)).delete(synchronize_session=False)
            db.query(admin_models.IXProcessStepRoles).filter(admin_models.IXProcessStepRoles.STEP_RULE_ID.in_(rule_ids)).delete(synchronize_session=False)
            db.query(admin_models.IXProcessStepRules).filter(admin_models.IXProcessStepRules.ID.in_(rule_ids)).delete(synchronize_session=False)
        db.query(admin_models.IXProcessSteps).filter(admin_models.IXProcessSteps.ID.in_(step_ids)).delete(synchronize_session=False)

    db.flush()

    # Recreate steps, actions, rules, roles (same as add_process)
    new_step_id= queries.getMaxNVarCharId(db, admin_models.IXProcessSteps, "ID", "PSTEP-")
    new_action_id= queries.getMaxNVarCharId(db, admin_models.IXProcessStepActions, "ID", "PSACT-")
    new_rule_id= queries.getMaxNVarCharId(db, admin_models.IXProcessStepRules, "ID", "PSRULE-")
    new_rule_list_id= queries.getMaxNVarCharId(db, admin_models.IXProcessRuleList, "ID", "PSRLIST-")
    new_role_id= queries.getMaxNVarCharId(db, admin_models.IXProcessStepRoles, "ID", "PSROLE-")

    for step in process_data.processSteps or []:
        step_payload = {
            "id": f"PSTEP-{new_step_id}",
            "processConfigId": process_id,
            "taskName": step.taskName,
            "orderId": step.orderId,
            "condition": step.condition,
            "isParallel": step.isParallel,
            "slaDays": step.slaDays,
        }
        step_result = queries.createSingleEntry(db, step_payload, admin_models.IXProcessSteps, auto_commit=False)
        step_id = step_result["id"]

        if step.processAction:
            actions_payload = []
            for action in step.processAction:
                actions_payload.append({
                    "id": f"PSACT-{new_action_id}",
                    "processStepId": step_id,
                    "action": action.action,
                    "button": action.button,
                    "requestStatus": action.requestStatus,
                    "processStatus": action.processStatus,
                    "notificationId": action.emailNotification,
                    "smsId": action.smsNotification,
                })
            queries.createMultipleEntries(db, actions_payload, admin_models.IXProcessStepActions, auto_commit=False)

        if step.processRules:
            for rule in step.processRules:
                rule_payload = {
                    "id": f"PSRULE-{new_rule_id}",
                    "processStepId": step_id,
                    "name": rule.name,
                }
                rule_result = queries.createSingleEntry(db, rule_payload, admin_models.IXProcessStepRules, auto_commit=False)
                rule_id = rule_result["id"]

                if rule.rules:
                    rules_payload = []
                    for rule_item in rule.rules:
                        rules_payload.append({
                            "id": f"PSRLIST-{new_rule_list_id}",
                            "stepRuleId": rule_id,
                            "keyName": rule_item.key,
                            "operator": rule_item.operator,
                            "value": rule_item.value,
                            "andOr": rule_item.andOr,
                        })
                    queries.createMultipleEntries(db, rules_payload, admin_models.IXProcessRuleList, auto_commit=False)

                if rule.roles:
                    roles_payload = []
                    for role in rule.roles:
                        roles_payload.append({
                            "id": f"PSROLE-{new_role_id}",
                            "stepRuleId": rule_id,
                            "userType": role.userType,
                            "roleId": role.roleId,
                        })
                    queries.createMultipleEntries(db, roles_payload, admin_models.IXProcessStepRoles, auto_commit=False)

    db.commit()
    return {"status": True, "id": process_id}
