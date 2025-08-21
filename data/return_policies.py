"""
Return Policies Knowledge Base
Contains sample return policies for the RAG system
"""

RETURN_POLICIES = [
    "Returns are accepted within 30 days of purchase date for most items.",
    "Items must be in original condition with tags attached for returns.",
    "Electronics can be returned within 15 days if unopened and in original packaging.",
    "Sale items and clearance products are final sale and cannot be returned.",
    "Damaged or defective items can be returned at any time with proof of purchase.",
    "Custom or personalized items cannot be returned unless defective.",
    "Returns require original receipt or order confirmation email.",
    "Refunds will be processed to the original payment method within 5-7 business days.",
    "Return shipping costs are the responsibility of the customer unless item is defective.",
    "Items purchased with store credit must be returned for store credit only.",
    "Seasonal items must be returned before the end of the season.",
    "Unopened software and digital products can be returned within 7 days.",
    "Clothing items can be returned within 30 days in unworn condition.",
    "Shoes must be returned in original box with no signs of wear.",
    "Jewelry returns require original packaging and certificates if applicable.",
    "Gift receipts allow returns for store credit only.",
    "International orders have a 45-day return window due to shipping times.",
    "Bulk orders over $500 require manager approval for returns.",
    "Health and beauty products cannot be returned if opened for hygiene reasons.",
    "Home appliances have a 90-day return window with original packaging."
]

RETURN_POLICY_CATEGORIES = {
    "electronics": [
        "Electronics can be returned within 15 days if unopened and in original packaging.",
        "Unopened software and digital products can be returned within 7 days."
    ],
    "clothing": [
        "Clothing items can be returned within 30 days in unworn condition.",
        "Items must be in original condition with tags attached for returns."
    ],
    "shoes": [
        "Shoes must be returned in original box with no signs of wear.",
        "Items must be in original condition with tags attached for returns."
    ],
    "sale_items": [
        "Sale items and clearance products are final sale and cannot be returned."
    ],
    "defective": [
        "Damaged or defective items can be returned at any time with proof of purchase.",
        "Return shipping costs are the responsibility of the customer unless item is defective."
    ],
    "custom": [
        "Custom or personalized items cannot be returned unless defective."
    ],
    "general": [
        "Returns are accepted within 30 days of purchase date for most items.",
        "Returns require original receipt or order confirmation email.",
        "Refunds will be processed to the original payment method within 5-7 business days."
    ]
}
