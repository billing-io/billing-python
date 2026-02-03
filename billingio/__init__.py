"""billing.io Python SDK -- official client library for the billing.io API.

Quick start::

    from billingio import BillingIO

    client = BillingIO(api_key="sk_test_...")
    checkout = client.checkouts.create(
        amount_usd=49.99,
        chain="tron",
        token="USDT",
    )
    print(checkout.checkout_id)
"""

from .client import BillingIO
from .errors import BillingIOError, WebhookVerificationError
from .pagination import auto_paginate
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
    PaymentLinkStatus,
    PaymentMethod,
    PaymentMethodList,
    PaymentMethodStatus,
    PaymentMethodType,
    PayoutIntent,
    PayoutIntentList,
    PayoutStatus,
    RenewalStatus,
    RevenueAccounting,
    RevenueEvent,
    RevenueEventList,
    Settlement,
    SettlementList,
    SettlementStatus,
    Subscription,
    SubscriptionList,
    SubscriptionPlan,
    SubscriptionPlanInterval,
    SubscriptionPlanList,
    SubscriptionPlanStatus,
    SubscriptionRenewal,
    SubscriptionRenewalList,
    SubscriptionStatus,
    Token,
    WebhookEndpoint,
    WebhookEndpointList,
)
from .webhooks import SIGNATURE_HEADER, verify_webhook_signature

__version__ = "2.0.0"

__all__ = [
    # Client
    "BillingIO",
    # Errors
    "BillingIOError",
    "WebhookVerificationError",
    # Types -- Checkouts
    "Chain",
    "Checkout",
    "CheckoutList",
    "CheckoutStatus",
    "CheckoutStatusResponse",
    "Token",
    # Types -- Customers
    "Customer",
    "CustomerList",
    "CustomerStatus",
    # Types -- Payment Methods
    "PaymentMethod",
    "PaymentMethodList",
    "PaymentMethodStatus",
    "PaymentMethodType",
    # Types -- Payment Links
    "PaymentLink",
    "PaymentLinkList",
    "PaymentLinkStatus",
    # Types -- Subscription Plans
    "SubscriptionPlan",
    "SubscriptionPlanInterval",
    "SubscriptionPlanList",
    "SubscriptionPlanStatus",
    # Types -- Subscriptions
    "Subscription",
    "SubscriptionList",
    "SubscriptionStatus",
    # Types -- Subscription Renewals
    "SubscriptionRenewal",
    "SubscriptionRenewalList",
    "RenewalStatus",
    # Types -- Entitlements
    "Entitlement",
    "EntitlementCheck",
    "EntitlementList",
    # Types -- Payout Intents
    "PayoutIntent",
    "PayoutIntentList",
    "PayoutStatus",
    # Types -- Settlements
    "Settlement",
    "SettlementList",
    "SettlementStatus",
    # Types -- Revenue Events
    "RevenueAccounting",
    "RevenueEvent",
    "RevenueEventList",
    # Types -- Adjustments
    "Adjustment",
    "AdjustmentList",
    "AdjustmentType",
    # Types -- Events & Webhooks
    "Event",
    "EventList",
    "EventType",
    "HealthResponse",
    "WebhookEndpoint",
    "WebhookEndpointList",
    # Webhooks
    "SIGNATURE_HEADER",
    "verify_webhook_signature",
    # Pagination
    "auto_paginate",
]
