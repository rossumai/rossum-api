from __future__ import annotations

from enum import Enum


class Resource(Enum):
    """Convenient representation of resources provided by Elis API.

    Value is always the corresponding URL part.
    """

    Annotation = "annotations"
    AnnotationProcessingDuration = "annotations/processing_duration"
    AutomationStats = "automation/insights"
    AutomationProjections = "automation/projections"
    AutomationTarget = "automation/targets"
    Auth = "auth"
    Connector = "connectors"
    Document = "documents"
    DocumentRelation = "document_relations"
    EmailTemplate = "email_templates"
    Engine = "engines"
    EngineField = "engine_fields"
    Group = "groups"
    Hook = "hooks"
    HookRunData = "hooks/logs"  # equivalent to hooks/run now
    HookTemplate = "hook_templates"
    Inbox = "inboxes"
    IntegrationCredential = "integration_credentials"
    IntegrationCredentialTestResult = "integration_credentials/test"
    Email = "emails"
    Label = "labels"
    Organization = "organizations"
    OrganizationGroup = "organization_groups"
    Queue = "queues"
    Relation = "relations"
    Rule = "rules"
    RulesExecutionLog = "rules_execution_logs"
    Schema = "schemas"
    Task = "tasks"
    Upload = "uploads"
    User = "users"
    Workspace = "workspaces"


NON_PAGINATED_RESOURCES: list[Resource] = [Resource.HookRunData]
