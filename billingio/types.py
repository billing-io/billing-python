"""Request and response types for the billing.io API.

All types are plain dataclasses with a ``from_dict`` class method that
builds an instance from the raw JSON dictionary returned by the API.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Literal, Optional


# ---------------------------------------------------------------------------
# String-literal type aliases (enum stand-ins)
# ---------------------------------------------------------------------------

Chain = Literal["tron", "arbitrum"]
"""Blockchain network."""

Token = Literal["USDT", "USDC"]
"""Stablecoin token."""

CheckoutStatus = Literal[
    "pending",
    "detected",
    "confirming",
    "confirmed",
    "expired",
    "failed",
]
"""Lifecycle status of a checkout."""

EventType = Literal[
    "checkout.created",
    "checkout.payment_detected",
    "checkout.confirming",
    "checkout.completed",
    "checkout.expired",
    "checkout.failed",
    "customer.created",
    "customer.updated",
    "payment_method.created",
    "payment_method.deleted",
    "subscription.created",
    "subscription.renewed",
    "subscription.cancelled",
    "subscription.expired",
    "payout.created",
    "payout.executed",
    "payout.failed",
]
"""Webhook event type."""

CustomerStatus = Literal["active", "archived"]
"""Lifecycle status of a customer."""

PaymentMethodType = Literal["wallet", "card", "bank_account"]
"""Type of payment method."""

PaymentMethodStatus = Literal["active", "expired", "revoked"]
"""Status of a payment method."""

PaymentLinkStatus = Literal["active", "inactive", "expired"]
"""Status of a payment link."""

SubscriptionPlanInterval = Literal["day", "week", "month", "year"]
"""Billing interval for a subscription plan."""

SubscriptionPlanStatus = Literal["active", "archived"]
"""Status of a subscription plan."""

SubscriptionStatus = Literal[
    "active",
    "past_due",
    "cancelled",
    "expired",
    "trialing",
]
"""Lifecycle status of a subscription."""

RenewalStatus = Literal["succeeded", "failed", "pending"]
"""Status of a subscription renewal attempt."""

PayoutStatus = Literal[
    "pending",
    "processing",
    "executed",
    "failed",
    "cancelled",
]
"""Lifecycle status of a payout intent."""

SettlementStatus = Literal["pending", "completed", "failed"]
"""Status of a settlement."""

AdjustmentType = Literal["refund", "chargeback", "credit", "debit"]
"""Type of revenue adjustment."""


# ---------------------------------------------------------------------------
# Resource models
# ---------------------------------------------------------------------------


@dataclass
class Checkout:
    """A crypto payment checkout."""

    checkout_id: str
    deposit_address: str
    chain: Chain
    token: Token
    amount_usd: float
    amount_atomic: str
    status: CheckoutStatus
    confirmations: int
    required_confirmations: int
    expires_at: str
    created_at: str
    tx_hash: Optional[str] = None
    detected_at: Optional[str] = None
    confirmed_at: Optional[str] = None
    metadata: Dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Checkout:
        return cls(
            checkout_id=data["checkout_id"],
            deposit_address=data["deposit_address"],
            chain=data["chain"],
            token=data["token"],
            amount_usd=data["amount_usd"],
            amount_atomic=data["amount_atomic"],
            status=data["status"],
            confirmations=data.get("confirmations", 0),
            required_confirmations=data.get("required_confirmations", 0),
            expires_at=data["expires_at"],
            created_at=data["created_at"],
            tx_hash=data.get("tx_hash"),
            detected_at=data.get("detected_at"),
            confirmed_at=data.get("confirmed_at"),
            metadata=data.get("metadata") or {},
        )


@dataclass
class CheckoutStatusResponse:
    """Lightweight status snapshot returned by the polling endpoint."""

    checkout_id: str
    status: CheckoutStatus
    confirmations: int
    required_confirmations: int
    polling_interval_ms: int
    tx_hash: Optional[str] = None
    detected_at: Optional[str] = None
    confirmed_at: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> CheckoutStatusResponse:
        return cls(
            checkout_id=data["checkout_id"],
            status=data["status"],
            confirmations=data.get("confirmations", 0),
            required_confirmations=data.get("required_confirmations", 0),
            polling_interval_ms=data.get("polling_interval_ms", 2000),
            tx_hash=data.get("tx_hash"),
            detected_at=data.get("detected_at"),
            confirmed_at=data.get("confirmed_at"),
        )


@dataclass
class CheckoutList:
    """A paginated list of checkouts."""

    data: List[Checkout]
    has_more: bool
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> CheckoutList:
        return cls(
            data=[Checkout.from_dict(c) for c in data.get("data", [])],
            has_more=data.get("has_more", False),
            next_cursor=data.get("next_cursor"),
        )


@dataclass
class WebhookEndpoint:
    """A registered webhook endpoint."""

    webhook_id: str
    url: str
    events: List[EventType]
    status: str
    created_at: str
    secret: Optional[str] = None
    description: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> WebhookEndpoint:
        return cls(
            webhook_id=data["webhook_id"],
            url=data["url"],
            events=data.get("events", []),
            status=data.get("status", "active"),
            created_at=data["created_at"],
            secret=data.get("secret"),
            description=data.get("description"),
        )


@dataclass
class WebhookEndpointList:
    """A paginated list of webhook endpoints."""

    data: List[WebhookEndpoint]
    has_more: bool
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> WebhookEndpointList:
        return cls(
            data=[WebhookEndpoint.from_dict(w) for w in data.get("data", [])],
            has_more=data.get("has_more", False),
            next_cursor=data.get("next_cursor"),
        )


@dataclass
class Event:
    """A webhook event."""

    event_id: str
    type: EventType
    checkout_id: str
    data: Checkout
    created_at: str

    @classmethod
    def from_dict(cls, raw: Dict[str, Any]) -> Event:
        return cls(
            event_id=raw["event_id"],
            type=raw["type"],
            checkout_id=raw["checkout_id"],
            data=Checkout.from_dict(raw["data"]),
            created_at=raw["created_at"],
        )


@dataclass
class EventList:
    """A paginated list of events."""

    data: List[Event]
    has_more: bool
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> EventList:
        return cls(
            data=[Event.from_dict(e) for e in data.get("data", [])],
            has_more=data.get("has_more", False),
            next_cursor=data.get("next_cursor"),
        )


@dataclass
class HealthResponse:
    """Service health status."""

    status: str
    version: str

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> HealthResponse:
        return cls(
            status=data["status"],
            version=data["version"],
        )


# ---------------------------------------------------------------------------
# Customers
# ---------------------------------------------------------------------------


@dataclass
class Customer:
    """A customer record."""

    customer_id: str
    email: str
    name: Optional[str]
    status: CustomerStatus
    created_at: str
    updated_at: str
    metadata: Dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Customer:
        return cls(
            customer_id=data["customer_id"],
            email=data["email"],
            name=data.get("name"),
            status=data.get("status", "active"),
            created_at=data["created_at"],
            updated_at=data["updated_at"],
            metadata=data.get("metadata") or {},
        )


@dataclass
class CustomerList:
    """A paginated list of customers."""

    data: List[Customer]
    has_more: bool
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> CustomerList:
        return cls(
            data=[Customer.from_dict(c) for c in data.get("data", [])],
            has_more=data.get("has_more", False),
            next_cursor=data.get("next_cursor"),
        )


# ---------------------------------------------------------------------------
# Payment Methods
# ---------------------------------------------------------------------------


@dataclass
class PaymentMethod:
    """A customer payment method."""

    payment_method_id: str
    customer_id: str
    type: PaymentMethodType
    status: PaymentMethodStatus
    is_default: bool
    label: Optional[str]
    created_at: str
    metadata: Dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> PaymentMethod:
        return cls(
            payment_method_id=data["payment_method_id"],
            customer_id=data["customer_id"],
            type=data["type"],
            status=data.get("status", "active"),
            is_default=data.get("is_default", False),
            label=data.get("label"),
            created_at=data["created_at"],
            metadata=data.get("metadata") or {},
        )


@dataclass
class PaymentMethodList:
    """A paginated list of payment methods."""

    data: List[PaymentMethod]
    has_more: bool
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> PaymentMethodList:
        return cls(
            data=[PaymentMethod.from_dict(p) for p in data.get("data", [])],
            has_more=data.get("has_more", False),
            next_cursor=data.get("next_cursor"),
        )


# ---------------------------------------------------------------------------
# Payment Links
# ---------------------------------------------------------------------------


@dataclass
class PaymentLink:
    """A reusable payment link."""

    payment_link_id: str
    url: str
    amount_usd: float
    chain: Chain
    token: Token
    status: PaymentLinkStatus
    created_at: str
    metadata: Dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> PaymentLink:
        return cls(
            payment_link_id=data["payment_link_id"],
            url=data["url"],
            amount_usd=data["amount_usd"],
            chain=data["chain"],
            token=data["token"],
            status=data.get("status", "active"),
            created_at=data["created_at"],
            metadata=data.get("metadata") or {},
        )


@dataclass
class PaymentLinkList:
    """A paginated list of payment links."""

    data: List[PaymentLink]
    has_more: bool
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> PaymentLinkList:
        return cls(
            data=[PaymentLink.from_dict(p) for p in data.get("data", [])],
            has_more=data.get("has_more", False),
            next_cursor=data.get("next_cursor"),
        )


# ---------------------------------------------------------------------------
# Subscription Plans
# ---------------------------------------------------------------------------


@dataclass
class SubscriptionPlan:
    """A subscription plan defining billing terms."""

    plan_id: str
    name: str
    amount_usd: float
    chain: Chain
    token: Token
    interval: SubscriptionPlanInterval
    interval_count: int
    status: SubscriptionPlanStatus
    created_at: str
    updated_at: str
    metadata: Dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> SubscriptionPlan:
        return cls(
            plan_id=data["plan_id"],
            name=data["name"],
            amount_usd=data["amount_usd"],
            chain=data["chain"],
            token=data["token"],
            interval=data["interval"],
            interval_count=data.get("interval_count", 1),
            status=data.get("status", "active"),
            created_at=data["created_at"],
            updated_at=data["updated_at"],
            metadata=data.get("metadata") or {},
        )


@dataclass
class SubscriptionPlanList:
    """A paginated list of subscription plans."""

    data: List[SubscriptionPlan]
    has_more: bool
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> SubscriptionPlanList:
        return cls(
            data=[SubscriptionPlan.from_dict(p) for p in data.get("data", [])],
            has_more=data.get("has_more", False),
            next_cursor=data.get("next_cursor"),
        )


# ---------------------------------------------------------------------------
# Subscriptions
# ---------------------------------------------------------------------------


@dataclass
class Subscription:
    """An active subscription."""

    subscription_id: str
    customer_id: str
    plan_id: str
    status: SubscriptionStatus
    current_period_start: str
    current_period_end: str
    created_at: str
    updated_at: str
    cancelled_at: Optional[str] = None
    metadata: Dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Subscription:
        return cls(
            subscription_id=data["subscription_id"],
            customer_id=data["customer_id"],
            plan_id=data["plan_id"],
            status=data.get("status", "active"),
            current_period_start=data["current_period_start"],
            current_period_end=data["current_period_end"],
            created_at=data["created_at"],
            updated_at=data["updated_at"],
            cancelled_at=data.get("cancelled_at"),
            metadata=data.get("metadata") or {},
        )


@dataclass
class SubscriptionList:
    """A paginated list of subscriptions."""

    data: List[Subscription]
    has_more: bool
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> SubscriptionList:
        return cls(
            data=[Subscription.from_dict(s) for s in data.get("data", [])],
            has_more=data.get("has_more", False),
            next_cursor=data.get("next_cursor"),
        )


# ---------------------------------------------------------------------------
# Subscription Renewals
# ---------------------------------------------------------------------------


@dataclass
class SubscriptionRenewal:
    """A subscription renewal attempt."""

    renewal_id: str
    subscription_id: str
    plan_id: str
    amount_usd: float
    status: RenewalStatus
    attempted_at: str
    next_retry_at: Optional[str] = None
    failed_reason: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> SubscriptionRenewal:
        return cls(
            renewal_id=data["renewal_id"],
            subscription_id=data["subscription_id"],
            plan_id=data["plan_id"],
            amount_usd=data["amount_usd"],
            status=data.get("status", "pending"),
            attempted_at=data["attempted_at"],
            next_retry_at=data.get("next_retry_at"),
            failed_reason=data.get("failed_reason"),
        )


@dataclass
class SubscriptionRenewalList:
    """A paginated list of subscription renewals."""

    data: List[SubscriptionRenewal]
    has_more: bool
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> SubscriptionRenewalList:
        return cls(
            data=[SubscriptionRenewal.from_dict(r) for r in data.get("data", [])],
            has_more=data.get("has_more", False),
            next_cursor=data.get("next_cursor"),
        )


# ---------------------------------------------------------------------------
# Entitlements
# ---------------------------------------------------------------------------


@dataclass
class Entitlement:
    """A subscription entitlement granting access to a feature."""

    entitlement_id: str
    subscription_id: str
    feature_key: str
    value: Optional[str]
    created_at: str
    updated_at: str

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Entitlement:
        return cls(
            entitlement_id=data["entitlement_id"],
            subscription_id=data["subscription_id"],
            feature_key=data["feature_key"],
            value=data.get("value"),
            created_at=data["created_at"],
            updated_at=data["updated_at"],
        )


@dataclass
class EntitlementList:
    """A paginated list of entitlements."""

    data: List[Entitlement]
    has_more: bool
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> EntitlementList:
        return cls(
            data=[Entitlement.from_dict(e) for e in data.get("data", [])],
            has_more=data.get("has_more", False),
            next_cursor=data.get("next_cursor"),
        )


@dataclass
class EntitlementCheck:
    """Result of an entitlement check."""

    has_access: bool
    feature_key: str
    subscription_id: Optional[str] = None
    value: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> EntitlementCheck:
        return cls(
            has_access=data["has_access"],
            feature_key=data["feature_key"],
            subscription_id=data.get("subscription_id"),
            value=data.get("value"),
        )


# ---------------------------------------------------------------------------
# Payout Intents
# ---------------------------------------------------------------------------


@dataclass
class PayoutIntent:
    """A payout intent."""

    payout_id: str
    amount_usd: float
    chain: Chain
    token: Token
    destination_address: str
    status: PayoutStatus
    created_at: str
    updated_at: str
    executed_at: Optional[str] = None
    tx_hash: Optional[str] = None
    metadata: Dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> PayoutIntent:
        return cls(
            payout_id=data["payout_id"],
            amount_usd=data["amount_usd"],
            chain=data["chain"],
            token=data["token"],
            destination_address=data["destination_address"],
            status=data.get("status", "pending"),
            created_at=data["created_at"],
            updated_at=data["updated_at"],
            executed_at=data.get("executed_at"),
            tx_hash=data.get("tx_hash"),
            metadata=data.get("metadata") or {},
        )


@dataclass
class PayoutIntentList:
    """A paginated list of payout intents."""

    data: List[PayoutIntent]
    has_more: bool
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> PayoutIntentList:
        return cls(
            data=[PayoutIntent.from_dict(p) for p in data.get("data", [])],
            has_more=data.get("has_more", False),
            next_cursor=data.get("next_cursor"),
        )


# ---------------------------------------------------------------------------
# Settlements
# ---------------------------------------------------------------------------


@dataclass
class Settlement:
    """A settlement record."""

    settlement_id: str
    payout_id: str
    amount_usd: float
    fee_usd: float
    net_usd: float
    status: SettlementStatus
    settled_at: Optional[str]
    created_at: str

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Settlement:
        return cls(
            settlement_id=data["settlement_id"],
            payout_id=data["payout_id"],
            amount_usd=data["amount_usd"],
            fee_usd=data.get("fee_usd", 0.0),
            net_usd=data.get("net_usd", 0.0),
            status=data.get("status", "pending"),
            settled_at=data.get("settled_at"),
            created_at=data["created_at"],
        )


@dataclass
class SettlementList:
    """A paginated list of settlements."""

    data: List[Settlement]
    has_more: bool
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> SettlementList:
        return cls(
            data=[Settlement.from_dict(s) for s in data.get("data", [])],
            has_more=data.get("has_more", False),
            next_cursor=data.get("next_cursor"),
        )


# ---------------------------------------------------------------------------
# Revenue Events
# ---------------------------------------------------------------------------


@dataclass
class RevenueEvent:
    """A revenue event record."""

    event_id: str
    type: str
    amount_usd: float
    currency: str
    source_id: str
    source_type: str
    created_at: str
    metadata: Dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> RevenueEvent:
        return cls(
            event_id=data["event_id"],
            type=data["type"],
            amount_usd=data["amount_usd"],
            currency=data.get("currency", "USD"),
            source_id=data["source_id"],
            source_type=data["source_type"],
            created_at=data["created_at"],
            metadata=data.get("metadata") or {},
        )


@dataclass
class RevenueEventList:
    """A paginated list of revenue events."""

    data: List[RevenueEvent]
    has_more: bool
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> RevenueEventList:
        return cls(
            data=[RevenueEvent.from_dict(r) for r in data.get("data", [])],
            has_more=data.get("has_more", False),
            next_cursor=data.get("next_cursor"),
        )


@dataclass
class RevenueAccounting:
    """Revenue accounting summary."""

    total_revenue_usd: float
    total_fees_usd: float
    net_revenue_usd: float
    period_start: str
    period_end: str

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> RevenueAccounting:
        return cls(
            total_revenue_usd=data["total_revenue_usd"],
            total_fees_usd=data["total_fees_usd"],
            net_revenue_usd=data["net_revenue_usd"],
            period_start=data["period_start"],
            period_end=data["period_end"],
        )


# ---------------------------------------------------------------------------
# Adjustments
# ---------------------------------------------------------------------------


@dataclass
class Adjustment:
    """A revenue adjustment (refund, chargeback, credit, or debit)."""

    adjustment_id: str
    type: AdjustmentType
    amount_usd: float
    reason: Optional[str]
    source_id: str
    source_type: str
    created_at: str
    metadata: Dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Adjustment:
        return cls(
            adjustment_id=data["adjustment_id"],
            type=data["type"],
            amount_usd=data["amount_usd"],
            reason=data.get("reason"),
            source_id=data["source_id"],
            source_type=data["source_type"],
            created_at=data["created_at"],
            metadata=data.get("metadata") or {},
        )


@dataclass
class AdjustmentList:
    """A paginated list of adjustments."""

    data: List[Adjustment]
    has_more: bool
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> AdjustmentList:
        return cls(
            data=[Adjustment.from_dict(a) for a in data.get("data", [])],
            has_more=data.get("has_more", False),
            next_cursor=data.get("next_cursor"),
        )
