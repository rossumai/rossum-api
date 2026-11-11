"""Type definitions for the Rossum API SDK."""

from __future__ import annotations

import typing
from enum import Enum
from typing import Any, Final, Literal

from rossum_api.utils import ObjectWithStatus

JsonDict = dict[str, Any]


class Unset(Enum):
    """Sentinel type for arguments that were not passed.

    Used to tell an omitted argument apart from an explicit ``None``, e.g. so that a partial
    update sends ``{"color": null}`` for ``color=None`` but leaves ``color`` out entirely when
    it is not passed.
    """

    UNSET = "UNSET"

    def __repr__(self) -> str:
        return "UNSET"


UNSET: Final = Unset.UNSET

HttpMethod = Literal["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"]

# Sideloads allow fetching related resources in a single request.
# See https://rossum.app/api/docs/openapi/api/hook/ for more information.
Sideload = Literal["content", "automation_blockers", "documents", "modifiers", "queues"]

# Super type for use with deserialize_default
RossumApiType = typing.TypeVar("RossumApiType")

# Specific type variables for different API entities
AnnotationType = typing.TypeVar("AnnotationType", bound=ObjectWithStatus)
ConnectorType = typing.TypeVar("ConnectorType")
DocumentType = typing.TypeVar("DocumentType")
DocumentRelationType = typing.TypeVar("DocumentRelationType")
EmailTemplateType = typing.TypeVar("EmailTemplateType")
EngineType = typing.TypeVar("EngineType")
EngineFieldType = typing.TypeVar("EngineFieldType")
GroupType = typing.TypeVar("GroupType")
HookType = typing.TypeVar("HookType")
HookRunDataType = typing.TypeVar("HookRunDataType")
HookTemplateType = typing.TypeVar("HookTemplateType")
InboxType = typing.TypeVar("InboxType")
IntegrationCredentialType = typing.TypeVar("IntegrationCredentialType")
EmailType = typing.TypeVar("EmailType")
LabelType = typing.TypeVar("LabelType")
OrganizationType = typing.TypeVar("OrganizationType")
OrganizationGroupType = typing.TypeVar("OrganizationGroupType")
QueueType = typing.TypeVar("QueueType")
RelationType = typing.TypeVar("RelationType")
RuleType = typing.TypeVar("RuleType")
RulesExecutionLogType = typing.TypeVar("RulesExecutionLogType")
SchemaType = typing.TypeVar("SchemaType")
TaskType = typing.TypeVar("TaskType", bound=ObjectWithStatus)
UploadType = typing.TypeVar("UploadType")
UserType = typing.TypeVar("UserType")
WorkspaceType = typing.TypeVar("WorkspaceType")
