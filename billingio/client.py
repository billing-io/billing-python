"""High-level client for the billing.io API.

Usage::

    from billingio import BillingIO

    client = BillingIO(api_key="sk_live_...")
    checkout = client.checkouts.create(
        amount_usd=49.99,
        chain="tron",
        token="USDT",
    )
    print(checkout.checkout_id)
"""

from __future__ import annotations

from typing import Dict, List, Optional

from ._http import _HTTPClient
from .types import (
    Adjustment,
    AdjustmentList,
    AdjustmentType,
    Chain,
    Checkout,
    CheckoutList,
    CheckoutStatus,
    CheckoutStatusResponse,
    Customer,
    CustomerList,
    CustomerStatus,
    Entitlement,
    EntitlementCheck,
    EntitlementList,
    Event,
    EventList,
    EventType,
    HealthResponse,
    PaymentLink,
    PaymentLinkList,
    PaymentMethod,
    PaymentMethodList,
    PaymentMethodType,
    PayoutIntent,
    PayoutIntentList,
    PayoutStatus,
    RevenueAccounting,
    RevenueEvent,
    RevenueEventList,
    Settlement,
    SettlementList,
    Subscription,
    SubscriptionList,
    SubscriptionPlan,
    SubscriptionPlanInterval,
    SubscriptionPlanList,
    SubscriptionRenewal,
    SubscriptionRenewalList,
    Token,
    WebhookEndpoint,
    WebhookEndpointList,
)

_DEFAULT_BASE_URL = "https://api.billing.io/v1"


# ========================================================================= #
# Resource namespaces
# ========================================================================= #


class _Checkouts:
    """Operations on the ``/checkouts`` resource."""

    def __init__(self, http: _HTTPClient) -> None:
        self._http = http

    def create(
        self,
        amount_usd: float,
        chain: Chain,
        token: Token,
        *,
        expires_in_seconds: int = 1800,
        metadata: Optional[Dict[str, str]] = None,
        idempotency_key: Optional[str] = None,
    ) -> Checkout:
        """Create a new checkout.

        Parameters
        ----------
        amount_usd:
            Payment amount in US dollars (min 0.01).
        chain:
            Blockchain network (``"tron"`` or ``"arbitrum"``).
        token:
            Stablecoin token (``"USDT"`` or ``"USDC"``).
        expires_in_seconds:
            Checkout TTL in seconds.  Must be between 300 and 86400.
            Defaults to 1800 (30 minutes).
        metadata:
            Arbitrary key-value pairs attached to the checkout (max 20 keys).
        idempotency_key:
            Client-generated UUID for safe retries.  Reusing a key with
            different parameters returns a 409.
        """
        body: Dict = {
            "amount_usd": amount_usd,
            "chain": chain,
            "token": token,
            "expires_in_seconds": expires_in_seconds,
        }
        if metadata is not None:
            body["metadata"] = metadata

        headers: Optional[Dict[str, str]] = None
        if idempotency_key is not None:
            headers = {"Idempotency-Key": idempotency_key}

        data = self._http.post("/checkouts", json=body, headers=headers)
        return Checkout.from_dict(data)

    def list(
        self,
        *,
        cursor: Optional[str] = None,
        limit: int = 25,
        status: Optional[CheckoutStatus] = None,
    ) -> CheckoutList:
        """Return a paginated list of checkouts, newest first.

        Parameters
        ----------
        cursor:
            Opaque cursor for the next page.  Omit for the first page.
        limit:
            Number of items per page (1--100, default 25).
        status:
            Filter by checkout status.
        """
        params = {"cursor": cursor, "limit": limit, "status": status}
        data = self._http.get("/checkouts", params=params)
        return CheckoutList.from_dict(data)

    def get(self, checkout_id: str) -> Checkout:
        """Retrieve a single checkout by ID.

        Parameters
        ----------
        checkout_id:
            The checkout identifier (prefixed ``co_``).
        """
        data = self._http.get(f"/checkouts/{checkout_id}")
        return Checkout.from_dict(data)

    def get_status(self, checkout_id: str) -> CheckoutStatusResponse:
        """Lightweight status endpoint optimised for polling.

        Parameters
        ----------
        checkout_id:
            The checkout identifier (prefixed ``co_``).
        """
        data = self._http.get(f"/checkouts/{checkout_id}/status")
        return CheckoutStatusResponse.from_dict(data)


class _Webhooks:
    """Operations on the ``/webhooks`` resource."""

    def __init__(self, http: _HTTPClient) -> None:
        self._http = http

    def create(
        self,
        url: str,
        events: List[EventType],
        *,
        description: Optional[str] = None,
    ) -> WebhookEndpoint:
        """Register a new webhook endpoint.

        Parameters
        ----------
        url:
            HTTPS endpoint to receive events.
        events:
            Event types to subscribe to.
        description:
            Optional human-readable label (max 256 characters).
        """
        body: Dict = {"url": url, "events": events}
        if description is not None:
            body["description"] = description

        data = self._http.post("/webhooks", json=body)
        return WebhookEndpoint.from_dict(data)

    def list(
        self,
        *,
        cursor: Optional[str] = None,
        limit: int = 25,
    ) -> WebhookEndpointList:
        """Return a paginated list of webhook endpoints.

        Parameters
        ----------
        cursor:
            Opaque cursor for the next page.
        limit:
            Number of items per page (1--100, default 25).
        """
        params = {"cursor": cursor, "limit": limit}
        data = self._http.get("/webhooks", params=params)
        return WebhookEndpointList.from_dict(data)

    def get(self, webhook_id: str) -> WebhookEndpoint:
        """Retrieve a single webhook endpoint by ID.

        Parameters
        ----------
        webhook_id:
            The webhook endpoint identifier (prefixed ``we_``).
        """
        data = self._http.get(f"/webhooks/{webhook_id}")
        return WebhookEndpoint.from_dict(data)

    def delete(self, webhook_id: str) -> None:
        """Delete a webhook endpoint.

        Parameters
        ----------
        webhook_id:
            The webhook endpoint identifier (prefixed ``we_``).
        """
        self._http.delete(f"/webhooks/{webhook_id}")


class _Events:
    """Operations on the ``/events`` resource."""

    def __init__(self, http: _HTTPClient) -> None:
        self._http = http

    def list(
        self,
        *,
        cursor: Optional[str] = None,
        limit: int = 25,
        type: Optional[EventType] = None,
        checkout_id: Optional[str] = None,
    ) -> EventList:
        """Return a paginated list of webhook events, newest first.

        Parameters
        ----------
        cursor:
            Opaque cursor for the next page.
        limit:
            Number of items per page (1--100, default 25).
        type:
            Filter by event type.
        checkout_id:
            Filter events for a specific checkout.
        """
        params = {
            "cursor": cursor,
            "limit": limit,
            "type": type,
            "checkout_id": checkout_id,
        }
        data = self._http.get("/events", params=params)
        return EventList.from_dict(data)

    def get(self, event_id: str) -> Event:
        """Retrieve a single event by ID.

        Parameters
        ----------
        event_id:
            The event identifier (prefixed ``evt_``).
        """
        data = self._http.get(f"/events/{event_id}")
        return Event.from_dict(data)


class _Customers:
    """Operations on the ``/customers`` resource."""

    def __init__(self, http: _HTTPClient) -> None:
        self._http = http

    def create(
        self,
        email: str,
        *,
        name: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None,
    ) -> Customer:
        """Create a new customer.

        Parameters
        ----------
        email:
            Customer email address.
        name:
            Optional display name.
        metadata:
            Arbitrary key-value pairs attached to the customer (max 20 keys).
        """
        body: Dict = {"email": email}
        if name is not None:
            body["name"] = name
        if metadata is not None:
            body["metadata"] = metadata

        data = self._http.post("/customers", json=body)
        return Customer.from_dict(data)

    def list(
        self,
        *,
        cursor: Optional[str] = None,
        limit: int = 25,
        status: Optional[CustomerStatus] = None,
    ) -> CustomerList:
        """Return a paginated list of customers.

        Parameters
        ----------
        cursor:
            Opaque cursor for the next page.
        limit:
            Number of items per page (1--100, default 25).
        status:
            Filter by customer status.
        """
        params = {"cursor": cursor, "limit": limit, "status": status}
        data = self._http.get("/customers", params=params)
        return CustomerList.from_dict(data)

    def get(self, customer_id: str) -> Customer:
        """Retrieve a single customer by ID.

        Parameters
        ----------
        customer_id:
            The customer identifier (prefixed ``cus_``).
        """
        data = self._http.get(f"/customers/{customer_id}")
        return Customer.from_dict(data)

    def update(
        self,
        customer_id: str,
        *,
        email: Optional[str] = None,
        name: Optional[str] = None,
        status: Optional[CustomerStatus] = None,
        metadata: Optional[Dict[str, str]] = None,
    ) -> Customer:
        """Update an existing customer.

        Parameters
        ----------
        customer_id:
            The customer identifier (prefixed ``cus_``).
        email:
            Updated email address.
        name:
            Updated display name.
        status:
            Updated customer status.
        metadata:
            Replacement metadata key-value pairs.
        """
        body: Dict = {}
        if email is not None:
            body["email"] = email
        if name is not None:
            body["name"] = name
        if status is not None:
            body["status"] = status
        if metadata is not None:
            body["metadata"] = metadata

        data = self._http.patch(f"/customers/{customer_id}", json=body)
        return Customer.from_dict(data)


class _PaymentMethods:
    """Operations on the ``/payment-methods`` resource."""

    def __init__(self, http: _HTTPClient) -> None:
        self._http = http

    def create(
        self,
        customer_id: str,
        type: PaymentMethodType,
        *,
        label: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None,
    ) -> PaymentMethod:
        """Create a new payment method for a customer.

        Parameters
        ----------
        customer_id:
            The customer identifier (prefixed ``cus_``).
        type:
            Payment method type (``"wallet"``, ``"card"``, or ``"bank_account"``).
        label:
            Optional human-readable label.
        metadata:
            Arbitrary key-value pairs attached to the payment method.
        """
        body: Dict = {"customer_id": customer_id, "type": type}
        if label is not None:
            body["label"] = label
        if metadata is not None:
            body["metadata"] = metadata

        data = self._http.post("/payment-methods", json=body)
        return PaymentMethod.from_dict(data)

    def list(
        self,
        *,
        cursor: Optional[str] = None,
        limit: int = 25,
        customer_id: Optional[str] = None,
    ) -> PaymentMethodList:
        """Return a paginated list of payment methods.

        Parameters
        ----------
        cursor:
            Opaque cursor for the next page.
        limit:
            Number of items per page (1--100, default 25).
        customer_id:
            Filter by customer.
        """
        params = {"cursor": cursor, "limit": limit, "customer_id": customer_id}
        data = self._http.get("/payment-methods", params=params)
        return PaymentMethodList.from_dict(data)

    def update(
        self,
        payment_method_id: str,
        *,
        label: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None,
    ) -> PaymentMethod:
        """Update an existing payment method.

        Parameters
        ----------
        payment_method_id:
            The payment method identifier (prefixed ``pm_``).
        label:
            Updated human-readable label.
        metadata:
            Replacement metadata key-value pairs.
        """
        body: Dict = {}
        if label is not None:
            body["label"] = label
        if metadata is not None:
            body["metadata"] = metadata

        data = self._http.patch(f"/payment-methods/{payment_method_id}", json=body)
        return PaymentMethod.from_dict(data)

    def delete(self, payment_method_id: str) -> None:
        """Delete a payment method.

        Parameters
        ----------
        payment_method_id:
            The payment method identifier (prefixed ``pm_``).
        """
        self._http.delete(f"/payment-methods/{payment_method_id}")

    def set_default(self, payment_method_id: str) -> PaymentMethod:
        """Set a payment method as the default for its customer.

        Parameters
        ----------
        payment_method_id:
            The payment method identifier (prefixed ``pm_``).
        """
        data = self._http.post(f"/payment-methods/{payment_method_id}/default")
        return PaymentMethod.from_dict(data)


class _PaymentLinks:
    """Operations on the ``/payment-links`` resource."""

    def __init__(self, http: _HTTPClient) -> None:
        self._http = http

    def create(
        self,
        amount_usd: float,
        chain: Chain,
        token: Token,
        *,
        metadata: Optional[Dict[str, str]] = None,
    ) -> PaymentLink:
        """Create a new payment link.

        Parameters
        ----------
        amount_usd:
            Payment amount in US dollars.
        chain:
            Blockchain network (``"tron"`` or ``"arbitrum"``).
        token:
            Stablecoin token (``"USDT"`` or ``"USDC"``).
        metadata:
            Arbitrary key-value pairs attached to the payment link.
        """
        body: Dict = {
            "amount_usd": amount_usd,
            "chain": chain,
            "token": token,
        }
        if metadata is not None:
            body["metadata"] = metadata

        data = self._http.post("/payment-links", json=body)
        return PaymentLink.from_dict(data)

    def list(
        self,
        *,
        cursor: Optional[str] = None,
        limit: int = 25,
    ) -> PaymentLinkList:
        """Return a paginated list of payment links.

        Parameters
        ----------
        cursor:
            Opaque cursor for the next page.
        limit:
            Number of items per page (1--100, default 25).
        """
        params = {"cursor": cursor, "limit": limit}
        data = self._http.get("/payment-links", params=params)
        return PaymentLinkList.from_dict(data)


class _SubscriptionPlans:
    """Operations on the ``/subscriptions/plans`` resource."""

    def __init__(self, http: _HTTPClient) -> None:
        self._http = http

    def create(
        self,
        name: str,
        amount_usd: float,
        chain: Chain,
        token: Token,
        interval: SubscriptionPlanInterval,
        *,
        interval_count: int = 1,
        metadata: Optional[Dict[str, str]] = None,
    ) -> SubscriptionPlan:
        """Create a new subscription plan.

        Parameters
        ----------
        name:
            Human-readable plan name.
        amount_usd:
            Recurring charge amount in US dollars.
        chain:
            Blockchain network (``"tron"`` or ``"arbitrum"``).
        token:
            Stablecoin token (``"USDT"`` or ``"USDC"``).
        interval:
            Billing interval (``"day"``, ``"week"``, ``"month"``, or ``"year"``).
        interval_count:
            Number of intervals between charges.  Defaults to 1.
        metadata:
            Arbitrary key-value pairs attached to the plan.
        """
        body: Dict = {
            "name": name,
            "amount_usd": amount_usd,
            "chain": chain,
            "token": token,
            "interval": interval,
            "interval_count": interval_count,
        }
        if metadata is not None:
            body["metadata"] = metadata

        data = self._http.post("/subscriptions/plans", json=body)
        return SubscriptionPlan.from_dict(data)

    def list(
        self,
        *,
        cursor: Optional[str] = None,
        limit: int = 25,
    ) -> SubscriptionPlanList:
        """Return a paginated list of subscription plans.

        Parameters
        ----------
        cursor:
            Opaque cursor for the next page.
        limit:
            Number of items per page (1--100, default 25).
        """
        params = {"cursor": cursor, "limit": limit}
        data = self._http.get("/subscriptions/plans", params=params)
        return SubscriptionPlanList.from_dict(data)

    def update(
        self,
        plan_id: str,
        *,
        name: Optional[str] = None,
        status: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None,
    ) -> SubscriptionPlan:
        """Update an existing subscription plan.

        Parameters
        ----------
        plan_id:
            The plan identifier (prefixed ``plan_``).
        name:
            Updated plan name.
        status:
            Updated plan status.
        metadata:
            Replacement metadata key-value pairs.
        """
        body: Dict = {}
        if name is not None:
            body["name"] = name
        if status is not None:
            body["status"] = status
        if metadata is not None:
            body["metadata"] = metadata

        data = self._http.patch(f"/subscriptions/plans/{plan_id}", json=body)
        return SubscriptionPlan.from_dict(data)


class _Subscriptions:
    """Operations on the ``/subscriptions`` resource."""

    def __init__(self, http: _HTTPClient) -> None:
        self._http = http

    def create(
        self,
        customer_id: str,
        plan_id: str,
        *,
        metadata: Optional[Dict[str, str]] = None,
    ) -> Subscription:
        """Create a new subscription for a customer.

        Parameters
        ----------
        customer_id:
            The customer identifier (prefixed ``cus_``).
        plan_id:
            The plan identifier (prefixed ``plan_``).
        metadata:
            Arbitrary key-value pairs attached to the subscription.
        """
        body: Dict = {"customer_id": customer_id, "plan_id": plan_id}
        if metadata is not None:
            body["metadata"] = metadata

        data = self._http.post("/subscriptions", json=body)
        return Subscription.from_dict(data)

    def list(
        self,
        *,
        cursor: Optional[str] = None,
        limit: int = 25,
        customer_id: Optional[str] = None,
        status: Optional[str] = None,
    ) -> SubscriptionList:
        """Return a paginated list of subscriptions.

        Parameters
        ----------
        cursor:
            Opaque cursor for the next page.
        limit:
            Number of items per page (1--100, default 25).
        customer_id:
            Filter by customer.
        status:
            Filter by subscription status.
        """
        params = {
            "cursor": cursor,
            "limit": limit,
            "customer_id": customer_id,
            "status": status,
        }
        data = self._http.get("/subscriptions", params=params)
        return SubscriptionList.from_dict(data)

    def update(
        self,
        subscription_id: str,
        *,
        plan_id: Optional[str] = None,
        status: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None,
    ) -> Subscription:
        """Update an existing subscription.

        Parameters
        ----------
        subscription_id:
            The subscription identifier (prefixed ``sub_``).
        plan_id:
            Updated plan identifier for plan changes.
        status:
            Updated subscription status (e.g. ``"cancelled"``).
        metadata:
            Replacement metadata key-value pairs.
        """
        body: Dict = {}
        if plan_id is not None:
            body["plan_id"] = plan_id
        if status is not None:
            body["status"] = status
        if metadata is not None:
            body["metadata"] = metadata

        data = self._http.patch(f"/subscriptions/{subscription_id}", json=body)
        return Subscription.from_dict(data)


class _SubscriptionRenewals:
    """Operations on the ``/subscriptions/renewals`` resource."""

    def __init__(self, http: _HTTPClient) -> None:
        self._http = http

    def list(
        self,
        *,
        cursor: Optional[str] = None,
        limit: int = 25,
        subscription_id: Optional[str] = None,
        status: Optional[str] = None,
    ) -> SubscriptionRenewalList:
        """Return a paginated list of subscription renewal attempts.

        Parameters
        ----------
        cursor:
            Opaque cursor for the next page.
        limit:
            Number of items per page (1--100, default 25).
        subscription_id:
            Filter by subscription.
        status:
            Filter by renewal status.
        """
        params = {
            "cursor": cursor,
            "limit": limit,
            "subscription_id": subscription_id,
            "status": status,
        }
        data = self._http.get("/subscriptions/renewals", params=params)
        return SubscriptionRenewalList.from_dict(data)

    def retry(self, renewal_id: str) -> SubscriptionRenewal:
        """Retry a failed subscription renewal.

        Parameters
        ----------
        renewal_id:
            The renewal identifier (prefixed ``ren_``).
        """
        data = self._http.post(f"/subscriptions/renewals/{renewal_id}/retry")
        return SubscriptionRenewal.from_dict(data)


class _Entitlements:
    """Operations on the ``/subscriptions/entitlements`` resource."""

    def __init__(self, http: _HTTPClient) -> None:
        self._http = http

    def list(
        self,
        *,
        cursor: Optional[str] = None,
        limit: int = 25,
        subscription_id: Optional[str] = None,
    ) -> EntitlementList:
        """Return a paginated list of entitlements.

        Parameters
        ----------
        cursor:
            Opaque cursor for the next page.
        limit:
            Number of items per page (1--100, default 25).
        subscription_id:
            Filter by subscription.
        """
        params = {
            "cursor": cursor,
            "limit": limit,
            "subscription_id": subscription_id,
        }
        data = self._http.get("/subscriptions/entitlements", params=params)
        return EntitlementList.from_dict(data)

    def create(
        self,
        subscription_id: str,
        feature_key: str,
        *,
        value: Optional[str] = None,
    ) -> Entitlement:
        """Create a new entitlement for a subscription.

        Parameters
        ----------
        subscription_id:
            The subscription identifier (prefixed ``sub_``).
        feature_key:
            A unique key identifying the feature (e.g. ``"analytics"``).
        value:
            Optional value associated with the entitlement.
        """
        body: Dict = {
            "subscription_id": subscription_id,
            "feature_key": feature_key,
        }
        if value is not None:
            body["value"] = value

        data = self._http.post("/subscriptions/entitlements", json=body)
        return Entitlement.from_dict(data)

    def update(
        self,
        entitlement_id: str,
        *,
        value: Optional[str] = None,
    ) -> Entitlement:
        """Update an existing entitlement.

        Parameters
        ----------
        entitlement_id:
            The entitlement identifier (prefixed ``ent_``).
        value:
            Updated value associated with the entitlement.
        """
        body: Dict = {}
        if value is not None:
            body["value"] = value

        data = self._http.patch(
            f"/subscriptions/entitlements/{entitlement_id}", json=body
        )
        return Entitlement.from_dict(data)

    def delete(self, entitlement_id: str) -> None:
        """Delete an entitlement.

        Parameters
        ----------
        entitlement_id:
            The entitlement identifier (prefixed ``ent_``).
        """
        self._http.delete(f"/subscriptions/entitlements/{entitlement_id}")

    def check(
        self,
        customer_id: str,
        feature_key: str,
    ) -> EntitlementCheck:
        """Check whether a customer has access to a feature.

        Parameters
        ----------
        customer_id:
            The customer identifier (prefixed ``cus_``).
        feature_key:
            The feature key to check.
        """
        params = {"customer_id": customer_id, "feature_key": feature_key}
        data = self._http.get("/subscriptions/entitlements/check", params=params)
        return EntitlementCheck.from_dict(data)


class _PayoutIntents:
    """Operations on the ``/payouts`` resource."""

    def __init__(self, http: _HTTPClient) -> None:
        self._http = http

    def create(
        self,
        amount_usd: float,
        chain: Chain,
        token: Token,
        destination_address: str,
        *,
        metadata: Optional[Dict[str, str]] = None,
        idempotency_key: Optional[str] = None,
    ) -> PayoutIntent:
        """Create a new payout intent.

        Parameters
        ----------
        amount_usd:
            Payout amount in US dollars.
        chain:
            Blockchain network (``"tron"`` or ``"arbitrum"``).
        token:
            Stablecoin token (``"USDT"`` or ``"USDC"``).
        destination_address:
            On-chain address to send funds to.
        metadata:
            Arbitrary key-value pairs attached to the payout.
        idempotency_key:
            Client-generated UUID for safe retries.
        """
        body: Dict = {
            "amount_usd": amount_usd,
            "chain": chain,
            "token": token,
            "destination_address": destination_address,
        }
        if metadata is not None:
            body["metadata"] = metadata

        headers: Optional[Dict[str, str]] = None
        if idempotency_key is not None:
            headers = {"Idempotency-Key": idempotency_key}

        data = self._http.post("/payouts", json=body, headers=headers)
        return PayoutIntent.from_dict(data)

    def list(
        self,
        *,
        cursor: Optional[str] = None,
        limit: int = 25,
        status: Optional[PayoutStatus] = None,
    ) -> PayoutIntentList:
        """Return a paginated list of payout intents.

        Parameters
        ----------
        cursor:
            Opaque cursor for the next page.
        limit:
            Number of items per page (1--100, default 25).
        status:
            Filter by payout status.
        """
        params = {"cursor": cursor, "limit": limit, "status": status}
        data = self._http.get("/payouts", params=params)
        return PayoutIntentList.from_dict(data)

    def update(
        self,
        payout_id: str,
        *,
        metadata: Optional[Dict[str, str]] = None,
    ) -> PayoutIntent:
        """Update an existing payout intent.

        Parameters
        ----------
        payout_id:
            The payout identifier (prefixed ``po_``).
        metadata:
            Replacement metadata key-value pairs.
        """
        body: Dict = {}
        if metadata is not None:
            body["metadata"] = metadata

        data = self._http.patch(f"/payouts/{payout_id}", json=body)
        return PayoutIntent.from_dict(data)

    def execute(self, payout_id: str) -> PayoutIntent:
        """Execute a pending payout intent.

        Parameters
        ----------
        payout_id:
            The payout identifier (prefixed ``po_``).
        """
        data = self._http.post(f"/payouts/{payout_id}/execute")
        return PayoutIntent.from_dict(data)


class _Settlements:
    """Operations on the ``/payouts/settlements`` resource."""

    def __init__(self, http: _HTTPClient) -> None:
        self._http = http

    def list(
        self,
        *,
        cursor: Optional[str] = None,
        limit: int = 25,
        payout_id: Optional[str] = None,
        status: Optional[str] = None,
    ) -> SettlementList:
        """Return a paginated list of settlements.

        Parameters
        ----------
        cursor:
            Opaque cursor for the next page.
        limit:
            Number of items per page (1--100, default 25).
        payout_id:
            Filter by payout.
        status:
            Filter by settlement status.
        """
        params = {
            "cursor": cursor,
            "limit": limit,
            "payout_id": payout_id,
            "status": status,
        }
        data = self._http.get("/payouts/settlements", params=params)
        return SettlementList.from_dict(data)


class _RevenueEvents:
    """Operations on the ``/revenue/events`` and ``/revenue/accounting`` resources."""

    def __init__(self, http: _HTTPClient) -> None:
        self._http = http

    def list(
        self,
        *,
        cursor: Optional[str] = None,
        limit: int = 25,
        source_type: Optional[str] = None,
    ) -> RevenueEventList:
        """Return a paginated list of revenue events.

        Parameters
        ----------
        cursor:
            Opaque cursor for the next page.
        limit:
            Number of items per page (1--100, default 25).
        source_type:
            Filter by source type.
        """
        params = {"cursor": cursor, "limit": limit, "source_type": source_type}
        data = self._http.get("/revenue/events", params=params)
        return RevenueEventList.from_dict(data)

    def accounting(
        self,
        *,
        period_start: Optional[str] = None,
        period_end: Optional[str] = None,
    ) -> RevenueAccounting:
        """Retrieve a revenue accounting summary.

        Parameters
        ----------
        period_start:
            Start of the reporting period (ISO 8601 date string).
        period_end:
            End of the reporting period (ISO 8601 date string).
        """
        params = {"period_start": period_start, "period_end": period_end}
        data = self._http.get("/revenue/accounting", params=params)
        return RevenueAccounting.from_dict(data)


class _Adjustments:
    """Operations on the ``/revenue/adjustments`` resource."""

    def __init__(self, http: _HTTPClient) -> None:
        self._http = http

    def list(
        self,
        *,
        cursor: Optional[str] = None,
        limit: int = 25,
        type: Optional[AdjustmentType] = None,
    ) -> AdjustmentList:
        """Return a paginated list of revenue adjustments.

        Parameters
        ----------
        cursor:
            Opaque cursor for the next page.
        limit:
            Number of items per page (1--100, default 25).
        type:
            Filter by adjustment type.
        """
        params = {"cursor": cursor, "limit": limit, "type": type}
        data = self._http.get("/revenue/adjustments", params=params)
        return AdjustmentList.from_dict(data)

    def create(
        self,
        type: AdjustmentType,
        amount_usd: float,
        source_id: str,
        source_type: str,
        *,
        reason: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None,
    ) -> Adjustment:
        """Create a new revenue adjustment.

        Parameters
        ----------
        type:
            Adjustment type (``"refund"``, ``"chargeback"``, ``"credit"``,
            or ``"debit"``).
        amount_usd:
            Adjustment amount in US dollars.
        source_id:
            Identifier of the related resource.
        source_type:
            Type of the related resource.
        reason:
            Optional human-readable reason for the adjustment.
        metadata:
            Arbitrary key-value pairs attached to the adjustment.
        """
        body: Dict = {
            "type": type,
            "amount_usd": amount_usd,
            "source_id": source_id,
            "source_type": source_type,
        }
        if reason is not None:
            body["reason"] = reason
        if metadata is not None:
            body["metadata"] = metadata

        data = self._http.post("/revenue/adjustments", json=body)
        return Adjustment.from_dict(data)


class _Health:
    """Operations on the ``/health`` resource."""

    def __init__(self, http: _HTTPClient) -> None:
        self._http = http

    def get(self) -> HealthResponse:
        """Check whether the billing.io API is healthy."""
        data = self._http.get("/health")
        return HealthResponse.from_dict(data)


# ========================================================================= #
# Main client
# ========================================================================= #


class BillingIO:
    """Official Python client for the billing.io API.

    Parameters
    ----------
    api_key:
        Your secret API key (prefixed ``sk_live_`` or ``sk_test_``).
    base_url:
        Override the API base URL.  Defaults to
        ``https://api.billing.io/v1``.

    Example
    -------
    ::

        from billingio import BillingIO

        client = BillingIO(api_key="sk_test_...")
        checkout = client.checkouts.create(
            amount_usd=9.99,
            chain="tron",
            token="USDT",
        )
    """

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = _DEFAULT_BASE_URL,
    ) -> None:
        if not api_key:
            raise ValueError("api_key is required")

        self._http = _HTTPClient(api_key, base_url)

        self.checkouts = _Checkouts(self._http)
        """Access the :doc:`Checkouts <checkouts>` resource."""

        self.webhooks = _Webhooks(self._http)
        """Access the :doc:`Webhooks <webhooks>` resource."""

        self.events = _Events(self._http)
        """Access the :doc:`Events <events>` resource."""

        self.customers = _Customers(self._http)
        """Access the :doc:`Customers <customers>` resource."""

        self.payment_methods = _PaymentMethods(self._http)
        """Access the :doc:`Payment Methods <payment_methods>` resource."""

        self.payment_links = _PaymentLinks(self._http)
        """Access the :doc:`Payment Links <payment_links>` resource."""

        self.subscription_plans = _SubscriptionPlans(self._http)
        """Access the :doc:`Subscription Plans <subscription_plans>` resource."""

        self.subscriptions = _Subscriptions(self._http)
        """Access the :doc:`Subscriptions <subscriptions>` resource."""

        self.subscription_renewals = _SubscriptionRenewals(self._http)
        """Access the :doc:`Subscription Renewals <subscription_renewals>` resource."""

        self.entitlements = _Entitlements(self._http)
        """Access the :doc:`Entitlements <entitlements>` resource."""

        self.payout_intents = _PayoutIntents(self._http)
        """Access the :doc:`Payout Intents <payout_intents>` resource."""

        self.settlements = _Settlements(self._http)
        """Access the :doc:`Settlements <settlements>` resource."""

        self.revenue_events = _RevenueEvents(self._http)
        """Access the :doc:`Revenue Events <revenue_events>` resource."""

        self.adjustments = _Adjustments(self._http)
        """Access the :doc:`Adjustments <adjustments>` resource."""

        self.health = _Health(self._http)
        """Access the :doc:`Health <health>` resource."""
