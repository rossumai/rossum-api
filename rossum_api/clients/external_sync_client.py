from __future__ import annotations

import time
import warnings
from typing import TYPE_CHECKING, Generic, cast

import dacite

from rossum_api.clients.internal_sync_client import InternalSyncClient
from rossum_api.domain_logic.annotations import (
    ExportFileFormats,
    is_annotation_imported,
    validate_list_annotations_params,
    validate_sideload_query_params,
)
from rossum_api.domain_logic.documents import build_create_document_params
from rossum_api.domain_logic.emails import build_email_import_files
from rossum_api.domain_logic.integration_credentials import (
    build_integration_credential_payload,
)
from rossum_api.domain_logic.labels import build_label_apply_payload
from rossum_api.domain_logic.payloads import omit_unset
from rossum_api.domain_logic.resources import Resource
from rossum_api.domain_logic.search import build_search_params, validate_search_params
from rossum_api.domain_logic.tasks import is_task_succeeded
from rossum_api.domain_logic.upload import build_upload_files
from rossum_api.domain_logic.urls import (
    EMAIL_IMPORT_URL,
    LABELS_APPLY_URL,
    build_automation_insights_url,
    build_automation_projections_url,
    build_organization_limits_url,
    build_queue_automation_targets_url,
    build_resource_cancel_url,
    build_resource_confirm_url,
    build_resource_content_operations_url,
    build_resource_content_url,
    build_resource_delete_url,
    build_resource_processing_duration_url,
    build_resource_search_url,
    build_resource_start_url,
    build_resource_test_url,
    build_upload_url,
    parse_resource_id_from_url,
)
from rossum_api.models import DACITE_CONFIG, deserialize_default
from rossum_api.models.annotation import Annotation, AnnotationProcessingDuration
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
    IntegrationCredentialKind,
    IntegrationCredentialSecret,
    IntegrationCredentialSecretPatch,
    IntegrationCredentialTestResult,
)
from rossum_api.models.label import Label
from rossum_api.models.organization import Organization
from rossum_api.models.organization_group import OrganizationGroup
from rossum_api.models.organization_limit import OrganizationLimit
from rossum_api.models.queue import Queue
from rossum_api.models.relation import Relation
from rossum_api.models.rule import Rule
from rossum_api.models.rules_execution_logs import RulesExecutionLog
from rossum_api.models.schema import Schema
from rossum_api.models.task import Task
from rossum_api.models.upload import Upload
from rossum_api.models.user import User
from rossum_api.models.workspace import Workspace
from rossum_api.types import (
    UNSET,
    AnnotationType,
    ConnectorType,
    DocumentRelationType,
    DocumentType,
    EmailTemplateType,
    EmailType,
    EngineFieldType,
    EngineType,
    GroupType,
    HookRunDataType,
    HookTemplateType,
    HookType,
    InboxType,
    IntegrationCredentialType,
    LabelType,
    OrganizationGroupType,
    OrganizationType,
    QueueType,
    RelationType,
    RulesExecutionLogType,
    RuleType,
    SchemaType,
    TaskType,
    UploadType,
    UserType,
    WorkspaceType,
)

if TYPE_CHECKING:
    import pathlib
    from collections.abc import Callable, Iterator, Sequence
    from pathlib import Path
    from typing import Any

    import httpx

    from rossum_api.clients.types import (
        AnnotationOrdering,
        ConnectorOrdering,
        DocumentRelationOrdering,
        EmailTemplateOrdering,
        HookOrdering,
        IntegrationCredentialOrdering,
        LabelOrdering,
        OrganizationGroupOrdering,
        OrganizationOrdering,
        QueueOrdering,
        RelationOrdering,
        RuleOrdering,
        RulesExecutionLogOrdering,
        SchemaOrdering,
        UserOrdering,
        UserRoleOrdering,
        WorkspaceOrdering,
    )
    from rossum_api.dtos import Token, UserCredentials
    from rossum_api.models import Deserializer, ResponsePostProcessor
    from rossum_api.models.automation import (
        AutomationProjections,
        AutomationSetupExcludeBlocker,
        AutomationStats,
        AutomationTarget,
        AutomationTargetType,
        DatapointAutomationTarget,
        FieldErrorRateLimit,
    )
    from rossum_api.types import HttpMethod, Sideload, Unset


class SyncRossumAPIClient(
    Generic[
        AnnotationType,
        ConnectorType,
        DocumentType,
        DocumentRelationType,
        EmailTemplateType,
        EngineType,
        EngineFieldType,
        GroupType,
        HookType,
        HookRunDataType,
        HookTemplateType,
        InboxType,
        IntegrationCredentialType,
        EmailType,
        LabelType,
        OrganizationGroupType,
        OrganizationType,
        QueueType,
        RelationType,
        RuleType,
        RulesExecutionLogType,
        SchemaType,
        TaskType,
        UploadType,
        UserType,
        WorkspaceType,
    ]
):
    """Synchronous Rossum API Client.

    Parameters
    ----------
    base_url
        base API URL including the "/api" and version ("/v1") in the url path. For example
        "https://elis.rossum.ai/api/v1"
    deserializer
        pass a custom deserialization callable if different model classes should be returned
    response_post_processor
        pass a custom response post-processing callable
    """

    def __init__(
        self,
        base_url: str,
        credentials: UserCredentials | Token,
        *,
        deserializer: Deserializer | None = None,
        timeout: float | None = None,
        n_retries: int = 3,
        response_post_processor: ResponsePostProcessor | None = None,
    ) -> None:
        self._deserializer: Deserializer = deserializer or deserialize_default
        self.internal_client = InternalSyncClient(
            base_url,
            credentials,
            timeout=timeout,
            n_retries=n_retries,
            response_post_processor=response_post_processor,
        )

    # ##### QUEUE #####
    def retrieve_queue(self, queue_id: int) -> QueueType:
        """Retrieve a single :class:`~rossum_api.models.queue.Queue` object.

        Parameters
        ----------
        queue_id
            ID of a queue to be retrieved.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/queue/#retrieve-queue

        https://rossum.app/api/docs/openapi/api/queue/
        """
        queue = self.internal_client.fetch_resource(Resource.Queue, queue_id)
        return self._deserializer(Resource.Queue, queue)

    def list_queues(
        self, ordering: Sequence[QueueOrdering] = (), **filters: Any
    ) -> Iterator[QueueType]:
        """Retrieve all queue objects satisfying the specified filters.

        Parameters
        ----------
        ordering
            List of object names. Their IDs are used for sorting the results
        filters
            id: ID of a :class:`~rossum_api.models.queue.Queue`

            name: Name of a :class:`~rossum_api.models.queue.Queue`

            workspace: ID of a :class:`~rossum_api.models.workspace.Workspace`

            inbox: ID of an :class:`~rossum_api.models.inbox.Inbox`

            connector: ID of an :class:`~rossum_api.models.connector.Connector`

            webhooks: IDs of a :class:`~rossum_api.models.hook.Hooks`

            hooks: IDs of a :class:`~rossum_api.models.hook.Hooks`

            locale: :class:`~rossum_api.models.queue.Queue` object locale.

            dedicated_engine: ID of a `dedicated engine <https://rossum.app/api/docs/openapi/api/dedicated-engine/>`_

            generic_engine: ID of a `generic engine <https://rossum.app/api/docs/openapi/api/generic-engine/>`_

            deleting: Boolean filter - queue is being deleted (``delete_after`` is set)

        References
        ----------
        https://rossum.app/api/docs/openapi/api/queue/#list-queues
        """
        for q in self.internal_client.fetch_resources(Resource.Queue, ordering, **filters):
            yield self._deserializer(Resource.Queue, q)

    def create_new_queue(self, data: dict[str, Any]) -> QueueType:
        """Create a new :class:`~rossum_api.models.queue.Queue` object.

        Parameters
        ----------
        data
            :class:`~rossum_api.models.queue.Queue` object configuration.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/queue/#create-queue

        https://rossum.app/api/docs/openapi/api/queue/
        """
        queue = self.internal_client.create(Resource.Queue, data)
        return self._deserializer(Resource.Queue, queue)

    def delete_queue(self, queue_id: int) -> None:
        """Delete :class:`~rossum_api.models.queue.Queue` object.

        Parameters
        ----------
            ID of a queue to be deleted.

        Notes
        -----
        By default, the deletion will start after 24 hours.


        .. warning::
            It also deletes all the related objects. Please note that while the queue
            and related objects are being deleted the API may return inconsistent results.
            We strongly discourage from any interaction with the queue after being scheduled for deletion.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/queue/#delete-queue
        """
        return self.internal_client.delete(Resource.Queue, queue_id)

    def _import_document(
        self,
        url: str,
        files: Sequence[tuple[str | Path, str]],
        values: dict[str, Any] | None,
        metadata: dict[str, Any] | None,
    ) -> list[int]:
        """Depending on the endpoint, it either returns annotation IDs, or task IDs."""
        results = []
        for file_path, filename in files:
            with open(file_path, "rb") as fp:
                request_files = build_upload_files(fp.read(), filename, values, metadata)
                response_data = self.internal_client.upload(url, request_files)
                (result,) = response_data[
                    "results"
                ]  # We're uploading 1 file in 1 request, we can unpack
                results.append(parse_resource_id_from_url(result["annotation"]))
        return results

    def import_document(
        self,
        queue_id: int,
        files: Sequence[tuple[str | Path, str]],
        values: dict[str, Any] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> list[int]:
        """https://rossum.app/api/docs/openapi/guides/import-export/#upload-api.

        Deprecated now, consider upload_document.

        Parameters
        ----------
        queue_id
            ID of the queue to upload the files to
        files
            2-tuple containing current filepath and name to be used by Elis for the uploaded file
        values
            may be used to initialize datapoint values by setting the value of rir_field_names in the schema
        metadata
            will be set to newly created annotation object

        Returns
        -------
        annotation_ids
            list of IDs of created annotations, respects the order of `files` argument
        """
        url = build_upload_url(Resource.Queue, queue_id)
        return self._import_document(url, files, values, metadata)

    # ##### UPLOAD #####

    def upload_document(
        self,
        queue_id: int,
        files: Sequence[tuple[str | pathlib.Path, str]],
        values: dict[str, Any] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> list[TaskType]:
        """Do the same thing as import_document method, but uses a different endpoint.

        Parameters
        ----------
        queue_id
            ID of the queue to upload the files to
        files
            2-tuple containing current filepath and name to be used by Elis for the uploaded file
        values
            may be used to initialize datapoint values by setting the value of rir_field_names in the schema
        metadata
            will be set to newly created annotation object

        Returns
        -------
        task_responses
            list of Task object responses, respects the order of `files` argument
            Tasks can be polled using poll_task and if succeeded, will contain a
            link to an Upload object that contains info on uploaded documents/annotations

        References
        ----------
        https://rossum.app/api/docs/openapi/api/upload/#create-upload
        """
        url = f"uploads?queue={queue_id}"
        task_ids = self._import_document(url, files, values, metadata)
        return [self.retrieve_task(task_id) for task_id in task_ids]

    def retrieve_upload(self, upload_id: int) -> UploadType:
        """Retrieve `rossum_api.models.upload.Upload` object.

        Parameters
        ----------
        upload_id
            ID of an upload to be retrieved.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/upload/#retrieve-upload
        """
        upload = self.internal_client.fetch_resource(Resource.Upload, upload_id)
        return self._deserializer(Resource.Upload, upload)

    # ##### EXPORT #####

    def export_annotations_to_json(
        self, queue_id: int, **filters: Any
    ) -> Iterator[AnnotationType]:
        """Export annotations from the queue to JSON.

        Notes
        -----
        JSON export is paginated and returns the result in a way similar to other list_all methods.

        Parameters
        ----------
        queue_id
            ID of a queue annotions should be exported from.
        filters
            id
                Id of annotation to be exported, multiple ids may be separated by a comma.
            status
                :class:`~rossum_api.models.annotation.Annotation` status.
            modifier
                :class:`~rossum_api.models.user.User` id.
            arrived_at_before
                ISO 8601 timestamp (e.g. ``arrived_at_before=2019-11-15``).
            arrived_at_after
                ISO 8601 timestamp (e.g. ``arrived_at_after=2019-11-14``).
            exported_at_after
                ISO 8601 timestamp (e.g. ``exported_at_after=2019-11-14 12:00:00``).
            export_failed_at_before
                ISO 8601 timestamp (e.g. ``export_failed_at_before=2019-11-14 22:00:00``).
            export_failed_at_after
                ISO 8601 timestamp (e.g. ``export_failed_at_after=2019-11-14 12:00:00``).
            page_size
                Number of the documents to be exported.
                To be used together with ``page`` attribute. See `pagination <https://rossum.app/api/docs/openapi/guides/overview/#pagination>`_
            page
                Number of a page to be exported when using pagination.
                Useful for exports of large amounts of data.
                To be used together with the ``page_size`` attribute.

        Notes
        -----
            When the search filter is used, results are limited to 10 000.
            We suggest narrowing down the search query if there are this many results.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/queue/#export-annotations
        """
        for chunk in self.internal_client.export(Resource.Queue, queue_id, "json", **filters):
            # JSON export can be translated directly to Annotation object
            yield self._deserializer(Resource.Annotation, cast("dict", chunk))

    def export_annotations_to_file(
        self, queue_id: int, export_format: ExportFileFormats, **filters: Any
    ) -> Iterator[bytes]:
        """Export annotations from the queue to a desired export format.

        Notes
        -----
        JSON export is paginated and returns the result in a way similar to other list_all methods.

        Parameters
        ----------
        queue_id
            ID of a queue annotions should be exported from.
        export_format
            Target export format.
        filters
            id
                Id of annotation to be exported, multiple ids may be separated by a comma.
            status
                :class:`~rossum_api.models.annotation.Annotation` status.
            modifier
                :class:`~rossum_api.models.user.User` id.
            arrived_at_before
                ISO 8601 timestamp (e.g. ``arrived_at_before=2019-11-15``).
            arrived_at_after
                ISO 8601 timestamp (e.g. ``arrived_at_after=2019-11-14``).
            exported_at_after
                ISO 8601 timestamp (e.g. ``exported_at_after=2019-11-14 12:00:00``).
            export_failed_at_before
                ISO 8601 timestamp (e.g. ``export_failed_at_before=2019-11-14 22:00:00``).
            export_failed_at_after
                ISO 8601 timestamp (e.g. ``export_failed_at_after=2019-11-14 12:00:00``).
            page_size
                Number of the documents to be exported.
                To be used together with ``page`` attribute. See `pagination <https://rossum.app/api/docs/openapi/guides/overview/#pagination>`_
            page
                Number of a page to be exported when using pagination.
                Useful for exports of large amounts of data.
                To be used together with the ``page_size`` attribute.

        Notes
        -----
            When the search filter is used, results are limited to 10 000.
            We suggest narrowing down the search query if there are this many results.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/queue/#export-annotations
        """
        for chunk in self.internal_client.export(
            Resource.Queue,
            queue_id,
            export_format.value,
            **filters,
        ):
            yield cast("bytes", chunk)

    # ##### ORGANIZATIONS #####

    def list_organizations(
        self, ordering: Sequence[OrganizationOrdering] = (), **filters: Any
    ) -> Iterator[OrganizationType]:
        """Retrieve all organization objects satisfying the specified filters.

        Parameters
        ----------
        ordering
            List of object names. Their IDs are used for sorting the results
        filters
            id: ID of a :class:`~rossum_api.models.organization.Organization`

            name: Name of a :class:`~rossum_api.models.organization.Organization`

        References
        ----------
        https://rossum.app/api/docs/openapi/api/organization/#list-organizations
        """
        for o in self.internal_client.fetch_resources(Resource.Organization, ordering, **filters):
            yield self._deserializer(Resource.Organization, o)

    def retrieve_organization(self, org_id: int) -> OrganizationType:
        """Retrieve a single :class:`~rossum_api.models.organization.Qrganization` object.

        Parameters
        ----------
        org_id
            ID of an organization to be retrieved.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/organization/#retrieve-organization
        """
        organization = self.internal_client.fetch_resource(Resource.Organization, org_id)
        return self._deserializer(Resource.Organization, organization)

    def retrieve_own_organization(self) -> OrganizationType:
        """Retrieve organization of currently logged in user."""
        user: dict[Any, Any] = self.internal_client.fetch_resource(Resource.Auth, "user")
        organization_id = parse_resource_id_from_url(user["organization"])
        return self.retrieve_organization(organization_id)

    def retrieve_my_organization(self) -> OrganizationType:
        """Retrieve organization of currently logged in user."""
        warnings.warn(
            "`retrieve_my_organization` is deprecated and will be removed. Please use `retrieve_own_organization` instead.",
            DeprecationWarning,
            stacklevel=2,  # point to the users' code
        )
        return self.retrieve_own_organization()

    def retrieve_organization_limit(self, org_id: int) -> OrganizationLimit:
        """Retrieve limits for a given organization.

        Parameters
        ----------
        org_id
            ID of an organization whose limits are to be retrieved.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/organization/
        """
        url = build_organization_limits_url(org_id)
        response = self.internal_client.request_json("GET", url)
        result: OrganizationLimit = dacite.from_dict(
            OrganizationLimit, response, config=DACITE_CONFIG
        )
        return result

    # ##### ORGANIZATION GROUPS #####

    def list_organization_groups(
        self, ordering: Sequence[OrganizationGroupOrdering] = (), **filters: Any
    ) -> Iterator[OrganizationGroupType]:
        """Retrieve all organization group objects satisfying the specified filters.

        Parameters
        ----------
        ordering
            List of object names. Their IDs are used for sorting the results
        filters
            id: ID of a :class:`~rossum_api.models.organization_group.OrganizationGroup`

            name: Name of a :class:`~rossum_api.models.organization_group.OrganizationGroup`

        References
        ----------
        https://rossum.app/api/docs/openapi/api/organization-group/#list-organization-groups
        """
        for og in self.internal_client.fetch_resources(
            Resource.OrganizationGroup, ordering, **filters
        ):
            yield self._deserializer(Resource.OrganizationGroup, og)

    def retrieve_organization_group(self, org_group_id: int) -> OrganizationGroupType:
        """Retrieve a single :class:`~rossum_api.models.organization_group.OrganizationGroup` object.

        Parameters
        ----------
        org_group_id
            ID of an organization group to be retrieved.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/organization-group/#retrieve-organization-group
        """
        org_group = self.internal_client.fetch_resource(Resource.OrganizationGroup, org_group_id)
        return self._deserializer(Resource.OrganizationGroup, org_group)

    # ##### SCHEMAS #####

    def list_schemas(
        self, ordering: Sequence[SchemaOrdering] = (), **filters: Any
    ) -> Iterator[SchemaType]:
        """Retrieve all :class:`~rossum_api.models.schema.Schema` objects satisfying the specified filters.

        Parameters
        ----------
        ordering
            List of object names. Their URLs are used for sorting the results
        filters
            id: ID of a :class:`~rossum_api.models.schema.Schema`

            name: Name of a :class:`~rossum_api.models.schema.Schema`

            queue: ID of a :class:`~rossum_api.models.queue.Queue`

        References
        ----------
        https://rossum.app/api/docs/openapi/api/schema/#list-schemas

        https://rossum.app/api/docs/openapi/api/schema/
        """
        for s in self.internal_client.fetch_resources(Resource.Schema, ordering, **filters):
            yield self._deserializer(Resource.Schema, s)

    def retrieve_schema(self, schema_id: int) -> SchemaType:
        """Retrieve a single :class:`~rossum_api.models.schema.Schema` object.

        Parameters
        ----------
        schema_id
            ID of a schema to be retrieved.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/schema/#retrieve-schema

        https://rossum.app/api/docs/openapi/api/schema/
        """
        schema: dict[Any, Any] = self.internal_client.fetch_resource(Resource.Schema, schema_id)
        return self._deserializer(Resource.Schema, schema)

    def create_new_schema(self, data: dict[str, Any]) -> SchemaType:
        """Create a new :class:`~rossum_api.models.schema.Schema` object.

        Parameters
        ----------
        data
            :class:`~rossum_api.models.schema.Schema` object configuration.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/schema/#create-schema

        https://rossum.app/api/docs/openapi/api/schema/
        """
        schema = self.internal_client.create(Resource.Schema, data)
        return self._deserializer(Resource.Schema, schema)

    def delete_schema(self, schema_id: int) -> None:
        """Delete :class:`~rossum_api.models.schema.Schema` object.

        Parameters
        ----------
        schema_id
            ID of a schema to be deleted.

        Notes
        -----
        .. warning::
            In case the schema is linked to some objects, like queue or annotation, the deletion
            is not possible and the request will fail with 409 status code.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/schema/#delete-schema

        https://rossum.app/api/docs/openapi/api/schema/
        """
        return self.internal_client.delete(Resource.Schema, schema_id)

    # ##### USERS #####

    def list_users(
        self, ordering: Sequence[UserOrdering] = (), **filters: Any
    ) -> Iterator[UserType]:
        """Retrieve all :class:`~rossum_api.models.user.User` objects satisfying the specified filters.

        Parameters
        ----------
        ordering
            List of object names. Their URLs are used for sorting the results
        filters
            id: ID of a :class:`~rossum_api.models.user.User`

            username: Username of a :class:`~rossum_api.models.user.User`

            first_name: First name of a :class:`~rossum_api.models.user.User`

            last_name: Last name of a :class:`~rossum_api.models.user.User`

            email: Email address of a :class:`~rossum_api.models.user.User`

            is_active: Boolean filter - whether the :class:`~rossum_api.models.user.User` is active

            last_login: ISO 8601 timestamp filter for last login date

            groups: IDs of :class:`~rossum_api.models.group.Group` objects

            queue: ID of a :class:`~rossum_api.models.queue.Queue`

            deleted: Boolean filter - whether the :class:`~rossum_api.models.user.User` is deleted


        References
        ----------
        https://rossum.app/api/docs/openapi/api/user/#list-users

        https://rossum.app/api/docs/openapi/api/user/
        """
        for u in self.internal_client.fetch_resources(Resource.User, ordering, **filters):
            yield self._deserializer(Resource.User, u)

    def retrieve_user(self, user_id: int) -> UserType:
        """Retrieve a single :class:`~rossum_api.models.user.User` object.

        Parameters
        ----------
        user_id
            ID of a user to be retrieved.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/user/#retrieve-user

        https://rossum.app/api/docs/openapi/api/user/
        """
        user = self.internal_client.fetch_resource(Resource.User, user_id)
        return self._deserializer(Resource.User, user)

    # TODO: specific method in InternalSyncRossumAPIClient
    def change_user_password(self, new_password: str) -> dict:  # noqa: D102
        raise NotImplementedError

    # TODO: specific method in InternalSyncRossumAPIClient
    def reset_user_password(self, email: str) -> dict:  # noqa: D102
        raise NotImplementedError

    def create_new_user(self, data: dict[str, Any]) -> UserType:
        """https://rossum.app/api/docs/openapi/api/user/#create-user."""
        user = self.internal_client.create(Resource.User, data)
        return self._deserializer(Resource.User, user)

    # ##### ANNOTATIONS #####

    def retrieve_annotation(
        self,
        annotation_id: int,
        sideloads: Sequence[Sideload] = (),
        *,
        sideload_query_params: dict[str, dict[str, Any]] | None = None,
    ) -> AnnotationType:
        """Retrieve a single :class:`~rossum_api.models.annotation.Annotation` object.

        Parameters
        ----------
        annotation_id
            ID of an annotation to be retrieved.
        sideloads
            List of additional objects to sideload
        sideload_query_params
            Query parameters for the request of each sideload, keyed by a sideload name
            from ``sideloads`` (e.g. ``{"content": {"<param>": "<value>"}}``).

        References
        ----------
        https://rossum.app/api/docs/openapi/api/annotation/#retrieve-annotation

        https://rossum.app/api/docs/openapi/api/annotation/
        """
        validate_sideload_query_params(sideloads, sideload_query_params)
        annotation = self.internal_client.fetch_resource(Resource.Annotation, annotation_id)
        if sideloads:
            self.internal_client.sideload(
                annotation, sideloads, sideload_query_params=sideload_query_params
            )
        return self._deserializer(Resource.Annotation, annotation)

    def list_annotations(
        self,
        ordering: Sequence[AnnotationOrdering] = (),
        sideloads: Sequence[Sideload] = (),
        content_schema_ids: Sequence[str] = (),
        **filters: Any,
    ) -> Iterator[AnnotationType]:
        """Retrieve all :class:`~rossum_api.models.annotation.Annotation` objects satisfying the specified filters.

        Parameters
        ----------
        ordering
            List of object names. Their URLs are used for sorting the results
        sideloads
            List of additional objects to sideload
        content_schema_ids
            List of content schema IDs
        filters
            status: :class:`~rossum_api.models.annotation.Annotation` status, multiple values may be separated using a comma

            id: List of ids separated by a comma

            modifier: :class:`~rossum_api.models.user.User` id

            confirmed_by: :class:`~rossum_api.models.user.User` id

            deleted_by: :class:`~rossum_api.models.user.User` id

            exported_by: :class:`~rossum_api.models.user.User` id

            purged_by: :class:`~rossum_api.models.user.User` id

            rejected_by: :class:`~rossum_api.models.user.User` id

            assignees: :class:`~rossum_api.models.user.User` id, multiple values may be separated using a comma

            labels: :class:`~rossum_api.models.label.Label` id, multiple values may be separated using a comma

            document: :class:`~rossum_api.models.document.Document` id

            queue: List of :class:`~rossum_api.models.queue.Queue` ids separated by a comma

            queue__workspace: List of :class:`~rossum_api.models.workspace.Workspace` ids separated by a comma

            relations__parent: ID of parent annotation defined in related Relation object

            relations__type: Type of Relation that annotation belongs to

            relations__key: Key of Relation that annotation belongs to

            arrived_at_before: ISO 8601 timestamp (e.g. ``arrived_at_before=2019-11-15``)

            arrived_at_after: ISO 8601 timestamp (e.g. ``arrived_at_after=2019-11-14``)

            assigned_at_before: ISO 8601 timestamp (e.g. ``assigned_at_before=2019-11-15``)

            assigned_at_after: ISO 8601 timestamp (e.g. ``assigned_at_after=2019-11-14``)

            confirmed_at_before: ISO 8601 timestamp (e.g. ``confirmed_at_before=2019-11-15``)

            confirmed_at_after: ISO 8601 timestamp (e.g. ``confirmed_at_after=2019-11-14``)

            modified_at_before: ISO 8601 timestamp (e.g. ``modified_at_before=2019-11-15``)

            modified_at_after: ISO 8601 timestamp (e.g. ``modified_at_after=2019-11-14``)

            deleted_at_before: ISO 8601 timestamp (e.g. ``deleted_at_before=2019-11-15``)

            deleted_at_after: ISO 8601 timestamp (e.g. ``deleted_at_after=2019-11-14``)

            exported_at_before: ISO 8601 timestamp (e.g. ``exported_at_before=2019-11-14 22:00:00``)

            exported_at_after: ISO 8601 timestamp (e.g. ``exported_at_after=2019-11-14 12:00:00``)

            export_failed_at_before: ISO 8601 timestamp (e.g. ``export_failed_at_before=2019-11-14 22:00:00``)

            export_failed_at_after: ISO 8601 timestamp (e.g. ``export_failed_at_after=2019-11-14 12:00:00``)

            purged_at_before: ISO 8601 timestamp (e.g. ``purged_at_before=2019-11-15``)

            purged_at_after: ISO 8601 timestamp (e.g. ``purged_at_after=2019-11-14``)

            rejected_at_before: ISO 8601 timestamp (e.g. ``rejected_at_before=2019-11-15``)

            rejected_at_after: ISO 8601 timestamp (e.g. ``rejected_at_after=2019-11-14``)

            restricted_access: Boolean

            automated: Boolean

            has_email_thread_with_replies: Boolean (related email thread contains more than one incoming emails)

            has_email_thread_with_new_replies: Boolean (related email thread contains unread incoming email)

            search: String, see Annotation search

        References
        ----------
        https://rossum.app/api/docs/openapi/api/annotation/#list-annotations

        https://rossum.app/api/docs/openapi/api/annotation/
        """
        validate_list_annotations_params(sideloads, content_schema_ids)

        for annotation in self.internal_client.fetch_resources(
            Resource.Annotation, ordering, sideloads, content_schema_ids, **filters
        ):
            yield self._deserializer(Resource.Annotation, annotation)

    def search_for_annotations(
        self,
        query: dict | None = None,
        query_string: dict | None = None,
        ordering: Sequence[AnnotationOrdering] = (),
        sideloads: Sequence[Sideload] = (),
        **kwargs: Any,
    ) -> Iterator[AnnotationType]:
        """Search for :class:`~rossum_api.models.annotation.Annotation` objects.

        Parameters
        ----------
        query
            Query dictionary for advanced search
        query_string
            Query string dictionary for text search
        ordering
            List of object names. Their URLs are used for sorting the results
        sideloads
            List of additional objects to sideload
        kwargs
            Additional search parameters

        References
        ----------
        https://rossum.app/api/docs/openapi/api/annotation/#search-annotations

        https://rossum.app/api/docs/openapi/api/annotation/
        """
        validate_search_params(query, query_string)
        search_params = build_search_params(query, query_string)
        for annotation in self.internal_client.fetch_resources_by_url(
            build_resource_search_url(Resource.Annotation),
            ordering,
            sideloads,
            json=search_params,
            method="POST",
            **kwargs,
        ):
            yield self._deserializer(Resource.Annotation, annotation)

    def poll_annotation(
        self,
        annotation_id: int,
        predicate: Callable[[AnnotationType], bool],
        sleep_s: int = 3,
        sideloads: Sequence[Sideload] = (),
    ) -> AnnotationType:
        """Poll on Annotation until predicate is true.

        Sideloading is done only once after the predicate becomes true to avoid spamming the server.
        """
        resource = Resource.Annotation

        annotation_response = self.internal_client.fetch_resource(resource, annotation_id)
        # Deserialize early, we want the predicate to work with Annotation instances for convenience.
        annotation = self._deserializer(resource, annotation_response)

        while not predicate(annotation):
            time.sleep(sleep_s)
            annotation_response = self.internal_client.fetch_resource(resource, annotation_id)
            annotation = self._deserializer(resource, annotation_response)

        if sideloads:
            self.internal_client.sideload(annotation_response, sideloads)
        return self._deserializer(resource, annotation_response)

    def poll_annotation_until_imported(
        self, annotation_id: int, **poll_kwargs: Any
    ) -> AnnotationType:
        """Wait until annotation is imported.

        Parameters
        ----------
        annotation_id
            ID of an annotation to poll.
        poll_kwargs
            Additional keyword arguments passed to poll_annotation.
        """
        return self.poll_annotation(annotation_id, is_annotation_imported, **poll_kwargs)

    # ##### TASKS #####

    def retrieve_task(self, task_id: int) -> TaskType:
        """https://rossum.app/api/docs/openapi/api/task/#retrieve-task."""
        task = self.internal_client.fetch_resource(
            Resource.Task, task_id, request_params={"no_redirect": "True"}
        )
        return self._deserializer(Resource.Task, task)

    def poll_task(
        self, task_id: int, predicate: Callable[[TaskType], bool], sleep_s: int = 3
    ) -> TaskType:
        """Poll on Task until predicate is true.

        As with Annotation polling, there is no innate retry limit.
        """
        task = self.retrieve_task(task_id)

        while not predicate(task):
            time.sleep(sleep_s)
            task = self.retrieve_task(task_id)

        return task

    def poll_task_until_succeeded(self, task_id: int, sleep_s: int = 3) -> TaskType:
        """Poll on Task until it is succeeded."""
        return self.poll_task(task_id, is_task_succeeded, sleep_s)

    def upload_and_wait_until_imported(
        self, queue_id: int, filepath: str | pathlib.Path, filename: str, **poll_kwargs: Any
    ) -> AnnotationType:
        """Upload a single file and waiting until its annotation is imported in a single call."""
        (annotation_id,) = self.import_document(queue_id, [(filepath, filename)])
        return self.poll_annotation_until_imported(annotation_id, **poll_kwargs)

    def start_annotation(self, annotation_id: int) -> None:
        """Start annotation processing.

        Parameters
        ----------
        annotation_id
            ID of an annotation to be started.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/annotation/#start-validation

        https://rossum.app/api/docs/openapi/api/annotation/
        """
        self.internal_client.request_json(
            "POST", build_resource_start_url(Resource.Annotation, annotation_id)
        )

    def update_annotation(self, annotation_id: int, data: dict[str, Any]) -> AnnotationType:
        """Update an :class:`~rossum_api.models.annotation.Annotation` object.

        Parameters
        ----------
        annotation_id
            ID of an annotation to be updated.
        data
            :class:`~rossum_api.models.annotation.Annotation` object update data.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/annotation/#update-annotation

        https://rossum.app/api/docs/openapi/api/annotation/
        """
        annotation = self.internal_client.replace(Resource.Annotation, annotation_id, data)
        return self._deserializer(Resource.Annotation, annotation)

    def update_part_annotation(self, annotation_id: int, data: dict[str, Any]) -> AnnotationType:
        """Update part of an :class:`~rossum_api.models.annotation.Annotation` object.

        Parameters
        ----------
        annotation_id
            ID of an annotation to be updated.
        data
            Partial :class:`~rossum_api.models.annotation.Annotation` object update data.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/annotation/#partial-update-annotation

        https://rossum.app/api/docs/openapi/api/annotation/
        """
        annotation = self.internal_client.update(Resource.Annotation, annotation_id, data)
        return self._deserializer(Resource.Annotation, annotation)

    def bulk_update_annotation_data(
        self, annotation_id: int, operations: list[dict[str, Any]]
    ) -> None:
        """Bulk update annotation data.

        Parameters
        ----------
        annotation_id
            ID of an annotation to be updated.
        operations
            List of operations to perform on annotation data.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/annotation/

        https://rossum.app/api/docs/openapi/api/annotation/
        """
        self.internal_client.request_json(
            "POST",
            build_resource_content_operations_url(Resource.Annotation, annotation_id),
            json={"operations": operations},
        )

    def confirm_annotation(self, annotation_id: int) -> None:
        """Confirm annotation.

        Parameters
        ----------
        annotation_id
            ID of an annotation to be confirmed.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/annotation/#confirm-validation

        https://rossum.app/api/docs/openapi/api/annotation/
        """
        self.internal_client.request_json(
            "POST", build_resource_confirm_url(Resource.Annotation, annotation_id)
        )

    def create_new_annotation(self, data: dict[str, Any]) -> AnnotationType:
        """Create a new :class:`~rossum_api.models.annotation.Annotation` object.

        Parameters
        ----------
        data
            :class:`~rossum_api.models.annotation.Annotation` object configuration.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/annotation/#create-annotation

        https://rossum.app/api/docs/openapi/api/annotation/
        """
        annotation = self.internal_client.create(Resource.Annotation, data)
        return self._deserializer(Resource.Annotation, annotation)

    def delete_annotation(self, annotation_id: int) -> None:
        """Delete :class:`~rossum_api.models.annotation.Annotation` object.

        Parameters
        ----------
        annotation_id
            ID of an annotation to be deleted.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/annotation/#purge-deleted-annotations

        https://rossum.app/api/docs/openapi/api/annotation/
        """
        self.internal_client.request(
            "POST", url=build_resource_delete_url(Resource.Annotation, annotation_id)
        )

    def cancel_annotation(self, annotation_id: int) -> None:
        """Cancel :class:`~rossum_api.models.annotation.Annotation` object.

        Parameters
        ----------
        annotation_id
            ID of an annotation to be cancelled.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/annotation/#cancel-validation

        https://rossum.app/api/docs/openapi/api/annotation/
        """
        self.internal_client.request(
            "POST", url=build_resource_cancel_url(Resource.Annotation, annotation_id)
        )

    def retrieve_annotation_processing_duration(
        self, annotation_id: int
    ) -> AnnotationProcessingDuration:
        """Retrieve processing duration metrics for an :class:`~rossum_api.models.annotation.Annotation`.

        Parameters
        ----------
        annotation_id
            ID of an annotation to retrieve processing duration for.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/annotation/#annotation-processing-duration

        https://rossum.app/api/docs/openapi/api/annotation/
        """
        data = self.internal_client.request_json(
            "GET",
            build_resource_processing_duration_url(Resource.Annotation, annotation_id),
        )
        return self._deserializer(Resource.AnnotationProcessingDuration, data)

    # ##### DOCUMENTS #####

    def retrieve_document(self, document_id: int) -> DocumentType:
        """Retrieve a single :class:`~rossum_api.models.document.Document` object.

        Parameters
        ----------
        document_id
            ID of a document to be retrieved.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/document/#retrieve-document

        https://rossum.app/api/docs/openapi/api/document/
        """
        document: dict[Any, Any] = self.internal_client.fetch_resource(
            Resource.Document, document_id
        )
        return self._deserializer(Resource.Document, document)

    def retrieve_document_content(self, document_id: int) -> bytes:
        """Get the binary content of a document.

        Parameters
        ----------
        document_id
            ID of a document to retrieve content for.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/document/#retrieve-document-content

        https://rossum.app/api/docs/openapi/api/document/
        """
        document_content = self.internal_client.request(
            "GET", url=build_resource_content_url(Resource.Document, document_id)
        )
        return document_content.content

    def create_new_document(
        self,
        file_name: str,
        file_data: bytes,
        metadata: dict[str, Any] | None = None,
        parent: str | None = None,
    ) -> DocumentType:
        """Create a new :class:`~rossum_api.models.document.Document` object.

        Parameters
        ----------
        file_name
            Name of the file to be created.
        file_data
            Binary content of the file.
        metadata
            Optional metadata to attach to the document.
        parent
            Optional parent document URL.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/document/#create-document

        https://rossum.app/api/docs/openapi/api/document/
        """
        files = build_create_document_params(file_name, file_data, metadata, parent)
        document = self.internal_client.request_json(
            "POST", url=Resource.Document.value, files=files
        )
        return self._deserializer(Resource.Document, document)

    # ##### DOCUMENT RELATIONS #####

    def list_document_relations(
        self, ordering: Sequence[DocumentRelationOrdering] = (), **filters: Any
    ) -> Iterator[DocumentRelationType]:
        """Retrieve all :class:`~rossum_api.models.document_relation.DocumentRelation` objects satisfying the specified filters.

        Parameters
        ----------
        ordering
            List of object names. Their URLs are used for sorting the results
        filters
            id: ID of :class:`~rossum_api.models.document_relation.DocumentRelation`.

            type: Relation type.

            annotation: ID of :class:`~rossum_api.models.annotation.Annotation`.

            key: Document relation key

            documents: ID of related :class:`~rossum_api.models.document.Document`.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/document-relation/#list-document-relations

        https://rossum.app/api/docs/openapi/api/document-relation/
        """
        for dr in self.internal_client.fetch_resources(
            Resource.DocumentRelation, ordering, **filters
        ):
            yield self._deserializer(Resource.DocumentRelation, dr)

    def retrieve_document_relation(self, document_relation_id: int) -> DocumentRelationType:
        """Retrieve a single :class:`~rossum_api.models.document_relation.DocumentRelation` object.

        Parameters
        ----------
        document_relation_id
            ID of a document relation to be retrieved.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/document-relation/#retrieve-document-relation

        https://rossum.app/api/docs/openapi/api/document-relation/
        """
        document_relation = self.internal_client.fetch_resource(
            Resource.DocumentRelation, document_relation_id
        )

        return self._deserializer(Resource.DocumentRelation, document_relation)

    def create_new_document_relation(self, data: dict[str, Any]) -> DocumentRelationType:
        """Create a new :class:`~rossum_api.models.document_relation.DocumentRelation` object.

        Parameters
        ----------
        data
            :class:`~rossum_api.models.document_relation.DocumentRelation` object configuration.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/document-relation/#create-document-relation

        https://rossum.app/api/docs/openapi/api/document-relation/
        """
        document_relation = self.internal_client.create(Resource.DocumentRelation, data)

        return self._deserializer(Resource.DocumentRelation, document_relation)

    def update_document_relation(
        self, document_relation_id: int, data: dict[str, Any]
    ) -> DocumentRelationType:
        """Update a :class:`~rossum_api.models.document_relation.DocumentRelation` object.

        Parameters
        ----------
        document_relation_id
            ID of a document relation to be updated.
        data
            :class:`~rossum_api.models.document_relation.DocumentRelation` object configuration.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/document-relation/#update-document-relation

        https://rossum.app/api/docs/openapi/api/document-relation/
        """
        document_relation = self.internal_client.replace(
            Resource.DocumentRelation, document_relation_id, data
        )

        return self._deserializer(Resource.DocumentRelation, document_relation)

    def update_part_document_relation(
        self, document_relation_id: int, data: dict[str, Any]
    ) -> DocumentRelationType:
        """Update part of a :class:`~rossum_api.models.document_relation.DocumentRelation` object.

        Parameters
        ----------
        document_relation_id
            ID of a document relation to be updated.
        data
            :class:`~rossum_api.models.document_relation.DocumentRelation` object partial configuration.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/document-relation/#partial-update-document-relation

        https://rossum.app/api/docs/openapi/api/document-relation/
        """
        document_relation = self.internal_client.update(
            Resource.DocumentRelation, document_relation_id, data
        )

        return self._deserializer(Resource.DocumentRelation, document_relation)

    def delete_document_relation(self, document_relation_id: int) -> None:
        """Delete a :class:`~rossum_api.models.document_relation.DocumentRelation` object.

        Parameters
        ----------
        document_relation_id
            ID of a document relation to be deleted.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/document-relation/#delete-document-relation

        https://rossum.app/api/docs/openapi/api/document-relation/
        """
        self.internal_client.delete(Resource.DocumentRelation, document_relation_id)

    # ##### RELATIONS #####

    def list_relations(
        self, ordering: Sequence[RelationOrdering] = (), **filters: Any
    ) -> Iterator[RelationType]:
        """Retrieve all :class:`~rossum_api.models.relation.Relation` objects satisfying the specified filters.

        Parameters
        ----------
        ordering
            List of object names. Their URLs are used for sorting the results
        filters
            id: ID of the :class:`~rossum_api.models.relation.Relation`.

            type: Relation type, see :class:`~rossum_api.models.relation.RelationType`.

            parent: ID of parent :class:`~rossum_api.models.annotation.Annotation`.

            key: Relation key.

            annotation: ID of related :class:`~rossum_api.models.annotation.Annotation`.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/relation/#list-relations

        https://rossum.app/api/docs/openapi/api/relation/
        """
        for r in self.internal_client.fetch_resources(Resource.Relation, ordering, **filters):
            yield self._deserializer(Resource.Relation, r)

    def create_new_relation(self, data: dict[str, Any]) -> RelationType:
        """Create a new :class:`~rossum_api.models.relation.Relation` object.

        Parameters
        ----------
        data
            :class:`~rossum_api.models.relation.Relation` object configuration.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/relation/#create-relation

        https://rossum.app/api/docs/openapi/api/relation/
        """
        relation = self.internal_client.create(Resource.Relation, data)

        return self._deserializer(Resource.Relation, relation)

    # ##### WORKSPACES #####

    def list_workspaces(
        self, ordering: Sequence[WorkspaceOrdering] = (), **filters: Any
    ) -> Iterator[WorkspaceType]:
        """Retrieve all :class:`~rossum_api.models.workspace.Workspace` objects satisfying the specified filters.

        Parameters
        ----------
        ordering
            List of object names. Their URLs are used for sorting the results
        filters
            id: ID of a :class:`~rossum_api.models.workspace.Workspace`

            name: Name of a :class:`~rossum_api.models.workspace.Workspace`

            organization: ID of an :class:`~rossum_api.models.organization.Organization`

        References
        ----------
        https://rossum.app/api/docs/openapi/api/workspace/#list-workspaces

        https://rossum.app/api/docs/openapi/api/workspace/
        """
        for w in self.internal_client.fetch_resources(Resource.Workspace, ordering, **filters):
            yield self._deserializer(Resource.Workspace, w)

    def retrieve_workspace(self, workspace_id: int) -> WorkspaceType:
        """Retrieve a single :class:`~rossum_api.models.workspace.Workspace` object.

        Parameters
        ----------
        workspace_id
            ID of a workspace to be retrieved.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/workspace/#retrieve-workspace

        https://rossum.app/api/docs/openapi/api/workspace/
        """
        workspace = self.internal_client.fetch_resource(Resource.Workspace, workspace_id)

        return self._deserializer(Resource.Workspace, workspace)

    def create_new_workspace(self, data: dict[str, Any]) -> WorkspaceType:
        """Create a new :class:`~rossum_api.models.workspace.Workspace` object.

        Parameters
        ----------
        data
            :class:`~rossum_api.models.workspace.Workspace` object configuration.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/workspace/#create-workspace

        https://rossum.app/api/docs/openapi/api/workspace/
        """
        workspace = self.internal_client.create(Resource.Workspace, data)

        return self._deserializer(Resource.Workspace, workspace)

    def delete_workspace(self, workspace_id: int) -> None:
        """Delete :class:`rossum_api.models.workspace.Workspace` object.

        Parameters
        ----------
        workspace_id
            ID of a workspace to be deleted.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/workspace/#delete-workspace

        https://rossum.app/api/docs/openapi/api/workspace/
        """
        return self.internal_client.delete(Resource.Workspace, workspace_id)

    # ##### ENGINE #####

    def retrieve_engine(self, engine_id: int) -> EngineType:
        """Retrieve a single :class:`~rossum_api.models.engine.Engine` object.

        Parameters
        ----------
        engine_id
            ID of an engine to be retrieved.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/dedicated-engine/#retrieve-dedicated-engine

        https://rossum.app/api/docs/openapi/api/dedicated-engine/
        """
        engine = self.internal_client.fetch_resource(Resource.Engine, engine_id)
        return self._deserializer(Resource.Engine, engine)

    def list_engines(
        self, ordering: Sequence[str] = (), sideloads: Sequence[Sideload] = (), **filters: Any
    ) -> Iterator[EngineType]:
        """Retrieve all :class:`~rossum_api.models.engine.Engine` objects satisfying the specified filters.

        Parameters
        ----------
        ordering
            List of object names. Their URLs are used for sorting the results
        sideloads
            List of additional objects to sideload
        filters
            id: ID of an :class:`~rossum_api.models.engine.Engine`

            type: Type of an :class:`~rossum_api.models.engine.Engine`

            agenda_id: ID of the agenda associated with this engine

        References
        ----------
        https://rossum.app/api/docs/openapi/api/dedicated-engine/#list-dedicated-engines

        https://rossum.app/api/docs/openapi/api/dedicated-engine/
        """
        for c in self.internal_client.fetch_resources(
            Resource.Engine, ordering, sideloads, **filters
        ):
            yield self._deserializer(Resource.Engine, c)

    def retrieve_engine_fields(self, engine_id: int | None = None) -> Iterator[EngineFieldType]:
        """Retrieve all :class:`~rossum_api.models.engine.EngineField` objects satisfying the specified filters.

        Parameters
        ----------
        engine_id
            ID of an engine to retrieve fields for. If None, retrieves all engine fields.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/engine-field/

        https://rossum.app/api/docs/openapi/api/engine-field/
        """
        for engine_field in self.internal_client.fetch_resources(
            Resource.EngineField, engine=engine_id
        ):
            yield self._deserializer(Resource.EngineField, engine_field)

    def retrieve_engine_queues(self, engine_id: int) -> Iterator[QueueType]:
        """https://rossum.app/api/docs/openapi/api/queue/#list-queues."""
        for queue in self.internal_client.fetch_resources(Resource.Queue, engine=engine_id):
            yield self._deserializer(Resource.Queue, queue)

    # ##### INBOX #####

    def create_new_inbox(self, data: dict[str, Any]) -> InboxType:
        """Create a new :class:`~rossum_api.models.inbox.Inbox` object.

        Parameters
        ----------
        data
            :class:`~rossum_api.models.inbox.Inbox` object configuration.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/inbox/#create-inbox

        https://rossum.app/api/docs/openapi/api/inbox/
        """
        inbox = self.internal_client.create(Resource.Inbox, data)
        return self._deserializer(Resource.Inbox, inbox)

    # ##### EMAILS #####
    def retrieve_email(self, email_id: int) -> EmailType:
        """Retrieve a single `rossum_api.models.email.Email` object.

        Parameters
        ----------
        email_id
            ID of email to be retrieved

        References
        ----------
        https://rossum.app/api/docs/openapi/api/email/#retrieve-email

        https://rossum.app/api/docs/openapi/api/email/
        """
        email = self.internal_client.fetch_resource(Resource.Email, email_id)

        return self._deserializer(Resource.Email, email)

    def import_email(
        self, raw_message: bytes, recipient: str, mime_type: str | None = None
    ) -> str:
        """Import an email as raw data.

        Calling this endpoint starts an asynchronous process of creating an email object
        and importing its contents to the specified recipient inbox in Rossum.

        Parameters
        ----------
        raw_message
            Raw email data.
        recipient
            Email address of the inbox where the email will be imported.
        mime_type
            Mime type of imported files

        Returns
        -------
        str
            Task URL that can be used to track the import status.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/email/#import-email

        https://rossum.app/api/docs/openapi/api/email/
        """
        response = self.internal_client.request_json(
            "POST",
            url=EMAIL_IMPORT_URL,
            files=build_email_import_files(raw_message, recipient, mime_type),
        )
        return response["url"]

    # ##### EMAIL TEMPLATES #####

    def list_email_templates(
        self, ordering: Sequence[EmailTemplateOrdering] = (), **filters: Any
    ) -> Iterator[EmailTemplateType]:
        """Retrieve all :class:`~rossum_api.models.email_template.EmailTemplate` objects satisfying the specified filters.

        Parameters
        ----------
        ordering
            List of object names. Their URLs are used for sorting the results
        filters
            id: ID of an :class:`~rossum_api.models.email_template.EmailTemplate`

            queue: ID of a :class:`~rossum_api.models.queue.Queue`

            type: Type of the email template

            name: Name of the :class:`~rossum_api.models.email_template.EmailTemplate`

        References
        ----------
        https://rossum.app/api/docs/openapi/api/email-template/#list-email-templates

        https://rossum.app/api/docs/openapi/api/email-template/
        """
        for c in self.internal_client.fetch_resources(Resource.EmailTemplate, ordering, **filters):
            yield self._deserializer(Resource.EmailTemplate, c)

    def retrieve_email_template(self, email_template_id: int) -> EmailTemplateType:
        """Retrieve a single :class:`~rossum_api.models.email_template.EmailTemplate` object.

        Parameters
        ----------
        email_template_id
            ID of an email template to be retrieved.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/email-template/#retrieve-email-template

        https://rossum.app/api/docs/openapi/api/email-template/
        """
        email_template = self.internal_client.fetch_resource(
            Resource.EmailTemplate, email_template_id
        )
        return self._deserializer(Resource.EmailTemplate, email_template)

    def create_new_email_template(self, data: dict[str, Any]) -> EmailTemplateType:
        """Create a new :class:`~rossum_api.models.email_template.EmailTemplate` object.

        Parameters
        ----------
        data
            :class:`~rossum_api.models.email_template.EmailTemplate` object configuration.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/email-template/#create-email-template

        https://rossum.app/api/docs/openapi/api/email-template/
        """
        email_template = self.internal_client.create(Resource.EmailTemplate, data)
        return self._deserializer(Resource.EmailTemplate, email_template)

    # ##### LABELS #####
    def list_labels(
        self, ordering: Sequence[LabelOrdering] = (), **filters: Any
    ) -> Iterator[LabelType]:
        """Retrieve all :class:`~rossum_api.models.label.Label` objects satisfying the specified filters.

        Parameters
        ----------
        ordering
            List of object names. Their URLs are used for sorting the results.
        filters
            id: ID of a :class:`~rossum_api.models.label.Label` (or multiple IDs,
            comma-separated).

            name: Name of a :class:`~rossum_api.models.label.Label`.

            page_size: Number of results per page.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/label/#list-labels

        https://rossum.app/api/docs/openapi/api/label/
        """
        for label in self.internal_client.fetch_resources(Resource.Label, ordering, **filters):
            yield self._deserializer(Resource.Label, label)

    def retrieve_label(self, label_id: int) -> LabelType:
        """Retrieve a single :class:`~rossum_api.models.label.Label` object.

        Parameters
        ----------
        label_id
            ID of a label to be retrieved.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/label/#retrieve-label

        https://rossum.app/api/docs/openapi/api/label/
        """
        label = self.internal_client.fetch_resource(Resource.Label, label_id)
        return self._deserializer(Resource.Label, label)

    def create_new_label(
        self,
        *,
        name: str,
        organization: str | Unset = UNSET,
        color: str | Unset | None = UNSET,
    ) -> LabelType:
        """Create a new :class:`~rossum_api.models.label.Label` object.

        Parameters
        ----------
        name
            Text of the label.
        organization
            URL of the :class:`~rossum_api.models.organization.Organization` the label belongs to.
            Not sent if not passed.
        color
            Color of the label in RGB hex format (e.g. ``#FF5733``). Not sent if not passed.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/label/#create-label

        https://rossum.app/api/docs/openapi/api/label/
        """
        data = omit_unset(name=name, organization=organization, color=color)
        label = self.internal_client.create(Resource.Label, data)
        return self._deserializer(Resource.Label, label)

    def update_label(
        self,
        label_id: int,
        *,
        name: str,
        organization: str | Unset = UNSET,
        color: str | Unset | None = UNSET,
    ) -> LabelType:
        """Update a :class:`~rossum_api.models.label.Label` object.

        Parameters
        ----------
        label_id
            ID of a label to be updated.
        name
            Text of the label.
        organization
            URL of the :class:`~rossum_api.models.organization.Organization` the label belongs to.
            Not sent if not passed.
        color
            Color of the label in RGB hex format (e.g. ``#FF5733``). Not sent if not passed.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/label/#update-label

        https://rossum.app/api/docs/openapi/api/label/
        """
        data = omit_unset(name=name, organization=organization, color=color)
        label = self.internal_client.replace(Resource.Label, label_id, data)
        return self._deserializer(Resource.Label, label)

    def update_part_label(
        self,
        label_id: int,
        *,
        name: str | Unset = UNSET,
        organization: str | Unset = UNSET,
        color: str | Unset | None = UNSET,
    ) -> LabelType:
        """Update part of a :class:`~rossum_api.models.label.Label` object.

        Only the passed arguments are sent, so e.g. ``color=None`` removes the color of the label,
        while leaving ``color`` out keeps it unchanged.

        Parameters
        ----------
        label_id
            ID of a label to be updated.
        name
            Text of the label.
        organization
            URL of the :class:`~rossum_api.models.organization.Organization` the label belongs to.
        color
            Color of the label in RGB hex format (e.g. ``#FF5733``), or ``None`` to remove it.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/label/#partial-update-label

        https://rossum.app/api/docs/openapi/api/label/
        """
        data = omit_unset(name=name, organization=organization, color=color)
        label = self.internal_client.update(Resource.Label, label_id, data)
        return self._deserializer(Resource.Label, label)

    def delete_label(self, label_id: int) -> None:
        """Delete a :class:`~rossum_api.models.label.Label` object.

        Parameters
        ----------
        label_id
            ID of a label to be deleted.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/label/#delete-label

        https://rossum.app/api/docs/openapi/api/label/
        """
        return self.internal_client.delete(Resource.Label, label_id)

    def apply_labels(
        self,
        annotations: Sequence[str],
        add: Sequence[str] = (),
        remove: Sequence[str] = (),
    ) -> None:
        """Add and/or remove :class:`~rossum_api.models.label.Label` objects on annotations.

        Parameters
        ----------
        annotations
            URLs of :class:`~rossum_api.models.annotation.Annotation` objects to be labeled.
        add
            URLs of :class:`~rossum_api.models.label.Label` objects to be added.
        remove
            URLs of :class:`~rossum_api.models.label.Label` objects to be removed.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/label/#addremove-annotation-labels

        https://rossum.app/api/docs/openapi/api/label/
        """
        self.internal_client.request_json(
            "POST",
            LABELS_APPLY_URL,
            json=build_label_apply_payload(annotations, add, remove),
        )

    # ##### INTEGRATION CREDENTIALS #####
    def list_integration_credentials(
        self, ordering: Sequence[IntegrationCredentialOrdering] = (), **filters: Any
    ) -> Iterator[IntegrationCredentialType]:
        """Retrieve all :class:`~rossum_api.models.integration_credential.IntegrationCredential` objects satisfying the specified filters.

        Parameters
        ----------
        ordering
            List of object names. Their URLs are used for sorting the results.
        filters
            id: ID of an :class:`~rossum_api.models.integration_credential.IntegrationCredential`
            (or multiple IDs, comma-separated).

            name: Name of an :class:`~rossum_api.models.integration_credential.IntegrationCredential`.

            type: Type of an :class:`~rossum_api.models.integration_credential.IntegrationCredential`,
            see
            :class:`~rossum_api.models.integration_credential.IntegrationCredentialKind`.

            page_size: Number of results per page.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/integration-credential/#list-integration-credentials

        https://rossum.app/api/docs/openapi/api/integration-credential/
        """
        for credential in self.internal_client.fetch_resources(
            Resource.IntegrationCredential, ordering, **filters
        ):
            yield self._deserializer(Resource.IntegrationCredential, credential)

    def retrieve_integration_credential(
        self, integration_credential_id: int
    ) -> IntegrationCredentialType:
        """Retrieve a single :class:`~rossum_api.models.integration_credential.IntegrationCredential` object.

        Parameters
        ----------
        integration_credential_id
            ID of an integration credential to be retrieved.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/integration-credential/#retrieve-integration-credential

        https://rossum.app/api/docs/openapi/api/integration-credential/
        """
        credential = self.internal_client.fetch_resource(
            Resource.IntegrationCredential, integration_credential_id
        )
        return self._deserializer(Resource.IntegrationCredential, credential)

    def create_new_integration_credential(
        self,
        *,
        name: str,
        type: IntegrationCredentialKind,
        secret: IntegrationCredentialSecret,
    ) -> IntegrationCredentialType:
        """Create a new :class:`~rossum_api.models.integration_credential.IntegrationCredential` object.

        Parameters
        ----------
        name
            Name of the integration credential shown in the UI.
        type
            Type of the credential, see
            :class:`~rossum_api.models.integration_credential.IntegrationCredentialKind`.
        secret
            Credential secret matching ``type``, e.g.
            :class:`~rossum_api.models.integration_credential.CoupaSandOAuth2Secret` for ``coupa_sand_oauth2``.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/integration-credential/#create-integration-credential

        https://rossum.app/api/docs/openapi/api/integration-credential/
        """
        data = build_integration_credential_payload(name=name, type=type, secret=secret)
        credential = self.internal_client.create(Resource.IntegrationCredential, data)
        return self._deserializer(Resource.IntegrationCredential, credential)

    def update_integration_credential(
        self,
        integration_credential_id: int,
        *,
        name: str,
        type: IntegrationCredentialKind,
        secret: IntegrationCredentialSecret,
    ) -> IntegrationCredentialType:
        """Update an :class:`~rossum_api.models.integration_credential.IntegrationCredential` object.

        Parameters
        ----------
        integration_credential_id
            ID of an integration credential to be updated.
        name
            Name of the integration credential shown in the UI.
        type
            Type of the credential, see
            :class:`~rossum_api.models.integration_credential.IntegrationCredentialKind`.
            Cannot be changed after creation.
        secret
            Whole credential secret matching ``type``. Masked values may be sent back as the
            ``[redacted...]`` placeholder returned by the API to keep the stored value.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/integration-credential/#update-integration-credential

        https://rossum.app/api/docs/openapi/api/integration-credential/
        """
        data = build_integration_credential_payload(name=name, type=type, secret=secret)
        credential = self.internal_client.replace(
            Resource.IntegrationCredential, integration_credential_id, data
        )
        return self._deserializer(Resource.IntegrationCredential, credential)

    def update_part_integration_credential(
        self,
        integration_credential_id: int,
        *,
        name: str | Unset = UNSET,
        secret: IntegrationCredentialSecret | IntegrationCredentialSecretPatch | Unset = UNSET,
    ) -> IntegrationCredentialType:
        """Update part of an :class:`~rossum_api.models.integration_credential.IntegrationCredential` object.

        Only the passed arguments are sent.

        Parameters
        ----------
        integration_credential_id
            ID of an integration credential to be updated.
        name
            Name of the integration credential shown in the UI.
        secret
            Partial secret merged into the stored one, e.g.
            :class:`~rossum_api.models.integration_credential.CoupaSandOAuth2SecretPatch`
            with only the keys to change, or a whole secret.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/integration-credential/#partial-update-integration-credential

        https://rossum.app/api/docs/openapi/api/integration-credential/
        """
        data = build_integration_credential_payload(name=name, secret=secret)
        credential = self.internal_client.update(
            Resource.IntegrationCredential, integration_credential_id, data
        )
        return self._deserializer(Resource.IntegrationCredential, credential)

    def delete_integration_credential(self, integration_credential_id: int) -> None:
        """Delete an :class:`~rossum_api.models.integration_credential.IntegrationCredential` object.

        Parameters
        ----------
        integration_credential_id
            ID of an integration credential to be deleted.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/integration-credential/#delete-integration-credential

        https://rossum.app/api/docs/openapi/api/integration-credential/
        """
        return self.internal_client.delete(
            Resource.IntegrationCredential, integration_credential_id
        )

    def test_integration_credential(
        self,
        integration_credential_id: int,
        *,
        secret: IntegrationCredentialSecret | IntegrationCredentialSecretPatch | Unset = UNSET,
    ) -> IntegrationCredentialTestResult:
        """Test a saved integration credential against the external system.

        The tested object is an
        :class:`~rossum_api.models.integration_credential.IntegrationCredential`.

        Parameters
        ----------
        integration_credential_id
            ID of an integration credential to be tested.
        secret
            Optional partial secret merged into the stored one for this test only, with the same
            semantics as a partial update: pass only the keys to change. The merged secret is not
            saved, so an edit can be tested before submitting it. Not sent if not passed.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/integration-credential/#test-integration-credential

        https://rossum.app/api/docs/openapi/api/integration-credential/
        """
        data = self.internal_client.request_json(
            "POST",
            build_resource_test_url(Resource.IntegrationCredential, integration_credential_id),
            json=build_integration_credential_payload(secret=secret),
        )
        return self._deserializer(Resource.IntegrationCredentialTestResult, data)

    def test_unsaved_integration_credential(
        self, *, type: IntegrationCredentialKind, secret: IntegrationCredentialSecret
    ) -> IntegrationCredentialTestResult:
        """Test an integration credential configuration without saving it.

        The configuration is tested against the external system the same way as a saved
        :class:`~rossum_api.models.integration_credential.IntegrationCredential` would be.

        Parameters
        ----------
        type
            Type of the credential, see
            :class:`~rossum_api.models.integration_credential.IntegrationCredentialKind`.
        secret
            Credential secret matching ``type``, e.g.
            :class:`~rossum_api.models.integration_credential.CoupaSandOAuth2Secret` for ``coupa_sand_oauth2``.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/integration-credential/#test-unsaved-integration-credential

        https://rossum.app/api/docs/openapi/api/integration-credential/
        """
        data = self.internal_client.request_json(
            "POST",
            build_resource_test_url(Resource.IntegrationCredential),
            json=build_integration_credential_payload(type=type, secret=secret),
        )
        return self._deserializer(Resource.IntegrationCredentialTestResult, data)

    # ##### CONNECTORS #####

    def list_connectors(
        self, ordering: Sequence[ConnectorOrdering] = (), **filters: Any
    ) -> Iterator[ConnectorType]:
        """Retrieve all :class:`~rossum_api.models.connector.Connector` objects satisfying the specified filters.

        Parameters
        ----------
        ordering
            List of object names. Their URLs are used for sorting the results
        filters
            id: ID of a :class:`~rossum_api.models.connector.Connector`

            name: Name of the :class:`~rossum_api.models.connector.Connector`

            service_url: Service URL of the :class:`~rossum_api.models.connector.Connector`

        References
        ----------
        https://rossum.app/api/docs/openapi/api/connector/#list-connectors

        https://rossum.app/api/docs/openapi/api/connector/
        """
        for c in self.internal_client.fetch_resources(Resource.Connector, ordering, **filters):
            yield self._deserializer(Resource.Connector, c)

    def retrieve_connector(self, connector_id: int) -> ConnectorType:
        """Retrieve a single :class:`~rossum_api.models.connector.Connector` object.

        Parameters
        ----------
        connector_id
            ID of a connector to be retrieved.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/connector/#retrieve-connector

        https://rossum.app/api/docs/openapi/api/connector/
        """
        connector = self.internal_client.fetch_resource(Resource.Connector, connector_id)
        return self._deserializer(Resource.Connector, connector)

    def create_new_connector(self, data: dict[str, Any]) -> ConnectorType:
        """Create a new :class:`~rossum_api.models.connector.Connector` object.

        Parameters
        ----------
        data
            :class:`~rossum_api.models.connector.Connector` object configuration.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/connector/#create-connector

        https://rossum.app/api/docs/openapi/api/connector/
        """
        connector = self.internal_client.create(Resource.Connector, data)
        return self._deserializer(Resource.Connector, connector)

    # ##### HOOKS #####

    def list_hooks(
        self, ordering: Sequence[HookOrdering] = (), **filters: Any
    ) -> Iterator[HookType]:
        """Retrieve all :class:`~rossum_api.models.hook.Hook` objects satisfying the specified filters.

        Parameters
        ----------
        ordering
            List of object names. Their URLs are used for sorting the results
        filters
            id: ID of a :class:`~rossum_api.models.hook.Hook`

            name: Name of a :class:`~rossum_api.models.hook.Hook`

            type: Hook type. Possible values: ``webhook, function, job``

            queue: ID of a :class:`~rossum_api.models.queue.Queue`

            active: If set to true the hook is notified.

            config_url:

            config_app_url:

            extension_source: Import source of the extension.
            For more, see `Extension sources <https://rossum.app/api/docs/openapi/guides/extensions/>`_

        References
        ----------
        https://rossum.app/api/docs/openapi/api/hook/#list-hooks

        https://rossum.app/api/docs/openapi/api/hook/
        """
        for h in self.internal_client.fetch_resources(Resource.Hook, ordering, **filters):
            yield self._deserializer(Resource.Hook, h)

    def retrieve_hook(self, hook_id: int) -> HookType:
        """Retrieve a single :class:`~rossum_api.models.hook.Hook` object.

        Parameters
        ----------
        hook_id
            ID of a hook to be retrieved.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/hook/#retrieve-hook

        https://rossum.app/api/docs/openapi/api/hook/
        """
        hook = self.internal_client.fetch_resource(Resource.Hook, hook_id)
        return self._deserializer(Resource.Hook, hook)

    def create_new_hook(self, data: dict[str, Any]) -> HookType:
        """Create a new :class:`~rossum_api.models.hook.Hook` object.

        Parameters
        ----------
        data
            :class:`~rossum_api.models.hook.Hook` object configuration.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/hook/#create-hook

        https://rossum.app/api/docs/openapi/api/hook/
        """
        hook = self.internal_client.create(Resource.Hook, data)
        return self._deserializer(Resource.Hook, hook)

    def update_part_hook(self, hook_id: int, data: dict[str, Any]) -> HookType:
        """Update part of a :class:`~rossum_api.models.hook.Hook` object.

        Parameters
        ----------
        hook_id
            ID of a hook to be updated.
        data
            :class:`~rossum_api.models.hook.Hook` object partial configuration.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/hook/#partial-update-hook

        https://rossum.app/api/docs/openapi/api/hook/
        """
        hook = self.internal_client.update(Resource.Hook, hook_id, data)
        return self._deserializer(Resource.Hook, hook)

    def delete_hook(self, hook_id: int) -> None:
        """Delete a :class:`~rossum_api.models.hook.Hook` object.

        Parameters
        ----------
        hook_id
            ID of a hook to be deleted.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/hook/#delete-hook

        https://rossum.app/api/docs/openapi/api/hook/
        """
        return self.internal_client.delete(Resource.Hook, hook_id)

    def list_hook_run_data(self, **filters: Any) -> Iterator[HookRunDataType]:
        """Retrieve all :class:`~rossum_api.models.hook.HookRunData` objects satisfying the specified filters.

        Parameters
        ----------
        filters
            timestamp_before: ISO 8601 timestamp, filter logs triggered before this time

            timestamp_after: ISO 8601 timestamp, filter logs triggered after this time

            start_before: ISO 8601 timestamp, filter logs started before this time

            start_after: ISO 8601 timestamp, filter logs started after this time

            end_before: ISO 8601 timestamp, filter logs ended before this time

            end_after: ISO 8601 timestamp, filter logs ended after this time

            hook: ID of a :class:`~rossum_api.models.hook.Hook`

            log_level: Message log level, possible values ``INFO, ERROR, WARNING``

            request_id: Filter by request ID

            status: Filter by status

            status_code: HTTP status code

            queue: ID of a :class:`~rossum_api.models.queue.Queue`

            annotation: ID of a :class:`~rossum_api.models.annotation.Annotation`

            email: ID of a :class:`~rossum_api.models.email.Email`

            search: Full-text search

            page_size: Number of results per page (default 100)

        Notes
        -----
        The retention policy for the logs is set to 7 days.

        Returns at most 100 logs.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/hook/
        """
        for d in self.internal_client.fetch_resources(Resource.HookRunData, **filters):
            yield self._deserializer(Resource.HookRunData, d)

    # ##### HOOK TEMPLATES #####
    def list_hook_templates(self, **filters: Any) -> Iterator[HookTemplateType]:
        """Retrieve all :class:`~rossum_api.models.hook_template.HookTemplate` objects satisfying the specified filters.

        Parameters
        ----------
        filters
            id: ID of a :class:`~rossum_api.models.hook_template.HookTemplate`

            name: Name of a :class:`~rossum_api.models.hook_template.HookTemplate`

            type: Hook template type. Possible values: ``"webhook"``, ``"function"``

            extension_source: Import source of the extension.
            Possible values: ``"custom"``, ``"rossum_store"``

        References
        ----------
        https://rossum.app/api/docs/openapi/api/hook-template/#list-hook-templates

        https://rossum.app/api/docs/openapi/api/hook-template/
        """
        for ht in self.internal_client.fetch_resources(Resource.HookTemplate, **filters):
            yield self._deserializer(Resource.HookTemplate, ht)

    def retrieve_hook_template(self, hook_template_id: int) -> HookTemplateType:
        """Retrieve a single :class:`~rossum_api.models.hook_template.HookTemplate` object.

        Parameters
        ----------
        hook_template_id
            ID of a hook template to be retrieved.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/hook-template/#retrieve-hook-template

        https://rossum.app/api/docs/openapi/api/hook-template/
        """
        hook_template = self.internal_client.fetch_resource(
            Resource.HookTemplate, hook_template_id
        )
        return self._deserializer(Resource.HookTemplate, hook_template)

    # ##### RULES #####
    def list_rules(
        self, ordering: Sequence[RuleOrdering] = (), **filters: Any
    ) -> Iterator[RuleType]:
        """Retrieve all :class:`~rossum_api.models.rule.Rule` objects satisfying the specified filters.

        Parameters
        ----------
        ordering
            List of object names. Their URLs are used for sorting the results
        filters
            id: ID of a :class:`~rossum_api.models.rule.Rule`.

            name: Name of a :class:`~rossum_api.models.rule.Rule`.

            schema: ID of a :class:`~rossum_api.models.schema.Schema`.

            rule_template: URL of the rule template the rule was created from.

            organization: ID of a :class:`~rossum_api.models.organization.Organization`.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/rule/#list-rules

        https://rossum.app/api/docs/openapi/api/rule/
        """
        for r in self.internal_client.fetch_resources(Resource.Rule, ordering, **filters):
            yield self._deserializer(Resource.Rule, r)

    def retrieve_rule(self, rule_id: int) -> RuleType:
        """Retrieve a single :class:`~rossum_api.models.rule.Rule` object.

        Parameters
        ----------
        rule_id
            ID of a rule to be retrieved.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/rule/#retrieve-rule

        https://rossum.app/api/docs/openapi/api/rule/
        """
        rule = self.internal_client.fetch_resource(Resource.Rule, rule_id)
        return self._deserializer(Resource.Rule, rule)

    def create_new_rule(self, data: dict[str, Any]) -> RuleType:
        """Create a new :class:`~rossum_api.models.rule.Rule` object.

        Parameters
        ----------
        data
            :class:`~rossum_api.models.rule.Rule` object configuration.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/rule/#create-rule

        https://rossum.app/api/docs/openapi/api/rule/
        """
        rule = self.internal_client.create(Resource.Rule, data)
        return self._deserializer(Resource.Rule, rule)

    def update_part_rule(self, rule_id: int, data: dict[str, Any]) -> RuleType:
        """Update part of a :class:`~rossum_api.models.rule.Rule` object.

        Parameters
        ----------
        rule_id
            ID of a rule to be updated.
        data
            :class:`~rossum_api.models.rule.Rule` object partial configuration.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/rule/#update-rule

        https://rossum.app/api/docs/openapi/api/rule/
        """
        rule = self.internal_client.update(Resource.Rule, rule_id, data)
        return self._deserializer(Resource.Rule, rule)

    def delete_rule(self, rule_id: int) -> None:
        """Delete a :class:`~rossum_api.models.rule.Rule` object.

        Parameters
        ----------
        rule_id
            ID of a rule to be deleted.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/rule/#delete-rule

        https://rossum.app/api/docs/openapi/api/rule/
        """
        return self.internal_client.delete(Resource.Rule, rule_id)

    # ##### RULES EXECUTION LOGS #####

    def list_rules_execution_logs(
        self, ordering: Sequence[RulesExecutionLogOrdering] = (), **filters: Any
    ) -> Iterator[RulesExecutionLogType]:
        """Retrieve all :class:`~rossum_api.models.rules_execution_logs.RulesExecutionLog` objects.

        The iterator transparently fetches subsequent pages until exhausted.

        Parameters
        ----------
        ordering
            List of object names. Their URLs are used for sorting the results.
        filters
            rule: ID of a :class:`~rossum_api.models.rule.Rule` (or multiple IDs,
            comma-separated).

            queue: ID of a :class:`~rossum_api.models.queue.Queue`.

            annotation: ID of a :class:`~rossum_api.models.annotation.Annotation`.

            created_at_before: ISO 8601 timestamp, filter logs created before this time.

            created_at_after: ISO 8601 timestamp, filter logs created after this time.

            execution_result: ``success`` | ``failure`` | ``partial_success``
            (or multiple values, comma-separated).

            trigger_event: Trigger event (or multiple events, comma-separated).

            request_id: Filter by exact request ID.

            search: Full text search across log entry fields.

            page_size: Number of results per page (1-100, default 100).

        References
        ----------
        https://rossum.app/api/docs/openapi/api/rules-execution-log/
        """
        for d in self.internal_client.fetch_resources(
            Resource.RulesExecutionLog, ordering, **filters
        ):
            yield self._deserializer(Resource.RulesExecutionLog, d)

    # ##### QUEUE AUTOMATION #####

    def retrieve_automation_insights(self, queue_id: int) -> AutomationStats:
        """Retrieve current automation statistics for a queue.

        Parameters
        ----------
        queue_id
            ID of the queue.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/queue/#retrieve-automation-statistics
        """
        data = self.internal_client.request_json("GET", build_automation_insights_url(queue_id))
        return self._deserializer(Resource.AutomationStats, data)

    def retrieve_automation_projections(
        self,
        queue_id: int,
        fields: Sequence[FieldErrorRateLimit],
        exclude_blockers: Sequence[AutomationSetupExcludeBlocker] = (),
    ) -> AutomationProjections:
        """Project automation statistics for a queue given per-field error-rate limits.

        Parameters
        ----------
        queue_id
            ID of the queue.
        fields
            Per-field error-rate limits to project against.
        exclude_blockers
            Blocker types to exclude from the projection (``error_message`` and/or ``extension``).

        References
        ----------
        https://rossum.app/api/docs/openapi/api/queue/#retrieve-automation-projections
        """
        payload = {
            "fields": [
                {"schema_id": f.schema_id, "error_rate_limit": f.error_rate_limit} for f in fields
            ]
        }
        kwargs: dict[str, Any] = {"json": payload}
        if exclude_blockers:
            kwargs["params"] = {"exclude_blockers": ",".join(exclude_blockers)}
        data = self.internal_client.request_json(
            "POST",
            build_automation_projections_url(queue_id),
            **kwargs,
        )
        return self._deserializer(Resource.AutomationProjections, data)

    def list_automation_targets(self, queue_id: int) -> Iterator[AutomationTarget]:
        """List saved automation targets for a queue.

        Parameters
        ----------
        queue_id
            ID of the queue.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/queue/#list-automation-targets
        """
        data = self.internal_client.request_json(
            "GET", build_queue_automation_targets_url(queue_id)
        )
        for target in data.get("results", []):
            yield self._deserializer(Resource.AutomationTarget, target)

    def create_new_automation_target(
        self,
        queue_id: int,
        automation_rate_target: float,
        error_rate_target: float,
        datapoint_automation_targets: Sequence[DatapointAutomationTarget],
        target_type: AutomationTargetType = "automation_assistant_v1",
    ) -> None:
        """Create a new automation target for a queue.

        Parameters
        ----------
        queue_id
            ID of the queue.
        automation_rate_target
            Target automation rate (0.0 - 1.0).
        error_rate_target
            Target error rate (0.0 - 1.0).
        datapoint_automation_targets
            Per-field targets.
        target_type
            ``automation_assistant_v1`` for the assistant flow, ``legacy_thresholds`` for direct
            per-field threshold configuration.

        References
        ----------
        https://rossum.app/api/docs/openapi/api/queue/#save-automation-target
        """
        payload = {
            "automation_rate_target": automation_rate_target,
            "error_rate_target": error_rate_target,
            "datapoint_automation_targets": [
                {
                    "schema_id": t.schema_id,
                    "error_rate_target": t.error_rate_target,
                    "confidence_threshold": t.confidence_threshold,
                    "error_rate_limit": t.error_rate_limit,
                }
                for t in datapoint_automation_targets
            ],
            "type": target_type,
        }
        self.internal_client.request(
            "POST", build_queue_automation_targets_url(queue_id), json=payload
        )

    # ##### USER ROLES #####

    def list_user_roles(
        self, ordering: Sequence[UserRoleOrdering] = (), **filters: Any
    ) -> Iterator[GroupType]:
        """Retrieve all :class:`~rossum_api.models.group.Group` objects satisfying the specified filters.

        Parameters
        ----------
        ordering
            List of object names. Their URLs are used for sorting the results
        filters
            name: Name of :class:`~rossum_api.models.group.Group`


        References
        ----------
        https://rossum.app/api/docs/openapi/api/user-role/#list-user-roles

        https://rossum.app/api/docs/openapi/api/user-role/
        """
        for g in self.internal_client.fetch_resources(Resource.Group, ordering, **filters):
            yield self._deserializer(Resource.Group, g)

    # ##### GENERIC METHODS #####
    def request_paginated(self, url: str, *args: Any, **kwargs: Any) -> Iterator[dict]:
        """Request to endpoints with paginated response that do not have direct support in the client."""
        yield from self.internal_client.fetch_resources_by_url(url, *args, **kwargs)

    def request_cursor_paginated(self, url: str, *args: Any, **kwargs: Any) -> Iterator[dict]:
        """Request to endpoints with cursor-based paginated response."""
        yield from self.internal_client.cursor_fetch_resources_by_url(url, *args, **kwargs)

    def request_json(self, method: HttpMethod, *args: Any, **kwargs: Any) -> dict[str, Any]:
        """Request to endpoints that do not have direct support in the client and return plain JSON."""
        return self.internal_client.request_json(method, *args, **kwargs)

    def request(self, method: HttpMethod, *args: Any, **kwargs: Any) -> httpx.Response:
        """Request to endpoints that do not have direct support in the client and return plain response."""
        return self.internal_client.request(method, *args, **kwargs)

    def authenticate(self) -> None:  # noqa: D102
        self.internal_client._authenticate()


# Type alias for an SyncRossumAPIClient that uses the default deserializer
SyncRossumAPIClientWithDefaultDeserializer = SyncRossumAPIClient[
    Annotation,
    Connector,
    Document,
    DocumentRelation,
    EmailTemplate,
    Engine,
    EngineField,
    Group,
    Hook,
    HookRunData,
    HookTemplate,
    Inbox,
    IntegrationCredential,
    Email,
    Label,
    OrganizationGroup,
    Organization,
    Queue,
    Relation,
    Rule,
    RulesExecutionLog,
    Schema,
    Task,
    Upload,
    User,
    Workspace,
]
