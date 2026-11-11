from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING

import dacite

from rossum_api.domain_logic.resources import Resource
from rossum_api.models.annotation import Annotation, AnnotationProcessingDuration
from rossum_api.models.automation import AutomationProjections, AutomationStats, AutomationTarget
from rossum_api.models.connector import Connector
from rossum_api.models.document import Document
from rossum_api.models.document_relation import DocumentRelation
from rossum_api.models.email import Email
from rossum_api.models.email_template import EmailTemplate
from rossum_api.models.engine import Engine, EngineField
from rossum_api.models.group import Group
from rossum_api.models.hook import Hook, HookRunData
from rossum_api.models.hook_template import HookTemplate
from rossum_api.models.inbox import Inbox
from rossum_api.models.integration_credential import (
    IntegrationCredential,
    IntegrationCredentialTestResult,
)
from rossum_api.models.label import Label
from rossum_api.models.organization import Organization
from rossum_api.models.organization_group import OrganizationGroup
from rossum_api.models.queue import Queue
from rossum_api.models.relation import Relation
from rossum_api.models.rule import Rule
from rossum_api.models.rules_execution_logs import RulesExecutionLog
from rossum_api.models.schema import Schema
from rossum_api.models.task import Task
from rossum_api.models.upload import Upload
from rossum_api.models.user import User
from rossum_api.models.workspace import Workspace

if TYPE_CHECKING:
    from collections.abc import Callable
    from typing import Any

    import httpx

    from rossum_api.types import JsonDict, RossumApiType

    Deserializer = Callable[[Resource, JsonDict], RossumApiType]
    ResponsePostProcessor = Callable[[httpx.Response], Any]


RESOURCE_TO_MODEL = {
    Resource.Annotation: Annotation,
    Resource.AnnotationProcessingDuration: AnnotationProcessingDuration,
    Resource.AutomationStats: AutomationStats,
    Resource.AutomationProjections: AutomationProjections,
    Resource.AutomationTarget: AutomationTarget,
    Resource.Connector: Connector,
    Resource.Document: Document,
    Resource.DocumentRelation: DocumentRelation,
    Resource.EmailTemplate: EmailTemplate,
    Resource.Engine: Engine,
    Resource.EngineField: EngineField,
    Resource.Group: Group,
    Resource.Hook: Hook,
    Resource.HookRunData: HookRunData,
    Resource.HookTemplate: HookTemplate,
    Resource.Inbox: Inbox,
    Resource.IntegrationCredential: IntegrationCredential,
    Resource.IntegrationCredentialTestResult: IntegrationCredentialTestResult,
    Resource.Email: Email,
    Resource.Label: Label,
    Resource.Organization: Organization,
    Resource.OrganizationGroup: OrganizationGroup,
    Resource.Queue: Queue,
    Resource.Relation: Relation,
    Resource.Rule: Rule,
    Resource.RulesExecutionLog: RulesExecutionLog,
    Resource.Schema: Schema,
    Resource.Task: Task,
    Resource.Upload: Upload,
    Resource.User: User,
    Resource.Workspace: Workspace,
}


def _convert_key(key: str) -> str:
    """Convert reserved words to valid ones by adding _ to the end.

    Used in Email dataclass.
    """
    if key == "from_":
        return "from"

    return key


DACITE_CONFIG = dacite.Config(cast=[Enum], convert_key=_convert_key)


def deserialize_default(resource: Resource, payload: JsonDict) -> Any:
    """Deserialize payload into dataclasses using dacite.

    Dacite from_dict has some limitations and not all types will work easily,
    for example datetime.
    """
    model_class = RESOURCE_TO_MODEL[resource]

    if resource == Resource.Schema:
        return Schema.from_dict(payload)

    if resource == Resource.Rule:
        return Rule.from_dict(payload)

    if resource == Resource.IntegrationCredential:
        return IntegrationCredential.from_dict(payload)

    return dacite.from_dict(model_class, payload, config=DACITE_CONFIG)
