"""
MongoDB models using MongoEngine for the core application.
"""

import uuid
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
from mongoengine import (
    Document, EmbeddedDocument, fields, signals,
    queryset_manager, ValidationError
)
from django.contrib.auth.hashers import make_password, check_password
from django.core.exceptions import ObjectDoesNotExist


class TimestampMixin:
    """Mixin for adding timestamp fields to models."""

    created_at = fields.DateTimeField(
        required=True,
        default=lambda: datetime.now(timezone.utc)
    )
    updated_at = fields.DateTimeField(
        required=True,
        default=lambda: datetime.now(timezone.utc)
    )

    def clean(self):
        """Update updated_at on save."""
        if self.id:
            self.updated_at = datetime.now(timezone.utc)


class Address(EmbeddedDocument):
    """Address embedded document for user profiles."""

    street = fields.StringField(required=True, max_length=200)
    city = fields.StringField(required=True, max_length=100)
    state = fields.StringField(required=True, max_length=100)
    postal_code = fields.StringField(required=True, max_length=20)
    country = fields.StringField(required=True, max_length=100)
    is_primary = fields.BooleanField(default=False)


class UserProfile(EmbeddedDocument):
    """User profile embedded document."""

    first_name = fields.StringField(max_length=50)
    last_name = fields.StringField(max_length=50)
    phone = fields.StringField(max_length=20)
    date_of_birth = fields.DateTimeField()
    bio = fields.StringField(max_length=500)
    avatar_url = fields.URLField()
    addresses = fields.ListField(fields.EmbeddedDocumentField(Address))
    preferences = fields.DictField(default=dict)

    @property
    def full_name(self) -> str:
        """Return user's full name."""
        return f"{self.first_name or ''} {self.last_name or ''}".strip()


class User(Document, TimestampMixin):
    """
    MongoDB User model using MongoEngine.

    This model demonstrates MongoDB document structure with embedded
    documents and various field types.
    """

    # Primary identifier
    user_id = fields.UUIDField(
        required=True,
        binary=False,
        default=uuid.uuid4,
        unique=True
    )

    # Authentication fields
    email = fields.EmailField(required=True, unique=True)
    password_hash = fields.StringField(required=True, max_length=128)

    # User profile (embedded document)
    profile = fields.EmbeddedDocumentField(UserProfile, default=UserProfile)

    # Status and role fields
    is_active = fields.BooleanField(default=True)
    is_verified = fields.BooleanField(default=False)
    is_staff = fields.BooleanField(default=False)
    is_superuser = fields.BooleanField(default=False)

    # Role-based access
    role = fields.StringField(
        choices=['user', 'admin', 'moderator'],
        default='user'
    )

    # Authentication tokens
    refresh_tokens = fields.ListField(fields.StringField(), default=list)

    # Activity tracking
    last_login = fields.DateTimeField()
    login_count = fields.IntField(default=0)

    # Metadata
    metadata = fields.DictField(default=dict)
    tags = fields.ListField(fields.StringField(), default=list)

    meta = {
        'collection': 'users',
        'indexes': [
            'email',
            'user_id',
            'created_at',
            ('is_active', 'is_verified'),
            ('role', 'created_at'),
        ],
        'ordering': ['-created_at'],
    }

    def __str__(self) -> str:
        return f"{self.email} ({self.user_id})"

    def clean(self):
        """Validate model data."""
        super().clean()

        # Validate email format
        if '@' not in self.email:
            raise ValidationError('Invalid email format')

        # Validate password hash
        if not self.password_hash or len(self.password_hash) < 8:
            raise ValidationError('Password hash is required and must be at least 8 characters')

    @queryset_manager
    def active_users(cls, queryset):
        """Return only active users."""
        return queryset(is_active=True)

    @queryset_manager
    def verified_users(cls, queryset):
        """Return only verified users."""
        return queryset(is_active=True, is_verified=True)

    @classmethod
    def create_user(cls, email: str, password: str, **kwargs) -> 'User':
        """
        Create a new user with hashed password.

        Args:
            email: User email address
            password: Plain text password
            **kwargs: Additional user fields

        Returns:
            User instance
        """
        # Check if user already exists
        if cls.objects(email=email).first():
            raise ValidationError(f'User with email {email} already exists')

        # Hash the password
        password_hash = make_password(password)

        # Create user instance
        user = cls(
            email=email.lower().strip(),
            password_hash=password_hash,
            **kwargs
        )

        # Set profile data if provided
        if 'profile' in kwargs and isinstance(kwargs['profile'], dict):
            user.profile = UserProfile(**kwargs['profile'])

        return user

    def set_password(self, password: str):
        """
        Set user password with proper hashing.

        Args:
            password: Plain text password
        """
        self.password_hash = make_password(password)
        self.save()

    def check_password(self, password: str) -> bool:
        """
        Verify user password.

        Args:
            password: Plain text password to verify

        Returns:
            True if password matches, False otherwise
        """
        return check_password(password, self.password_hash)

    def update_last_login(self):
        """Update user's last login timestamp and count."""
        self.last_login = datetime.now(timezone.utc)
        self.login_count += 1
        self.save()

    def add_refresh_token(self, token: str):
        """
        Add a refresh token to the user's token list.

        Args:
            token: JWT refresh token
        """
        if token not in self.refresh_tokens:
            self.refresh_tokens.append(token)
            self.save()

    def remove_refresh_token(self, token: str):
        """
        Remove a refresh token from the user's token list.

        Args:
            token: JWT refresh token to remove
        """
        if token in self.refresh_tokens:
            self.refresh_tokens.remove(token)
            self.save()

    def revoke_all_tokens(self):
        """Revoke all refresh tokens for this user."""
        self.refresh_tokens = []
        self.save()

    def update_profile(self, profile_data: Dict[str, Any]):
        """
        Update user profile information.

        Args:
            profile_data: Dictionary of profile fields to update
        """
        if not self.profile:
            self.profile = UserProfile()

        for key, value in profile_data.items():
            if hasattr(self.profile, key):
                setattr(self.profile, key, value)

        self.save()

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert user to dictionary representation.

        Returns:
            Dictionary representation of user
        """
        return {
            'user_id': str(self.user_id),
            'email': self.email,
            'profile': {
                'first_name': self.profile.first_name,
                'last_name': self.profile.last_name,
                'full_name': self.profile.full_name,
                'phone': self.profile.phone,
                'bio': self.profile.bio,
                'avatar_url': self.profile.avatar_url,
            } if self.profile else None,
            'is_active': self.is_active,
            'is_verified': self.is_verified,
            'role': self.role,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'login_count': self.login_count,
        }


class Product(Document, TimestampMixin):
    """
    MongoDB Product model demonstrating various field types.
    """

    # Product identifiers
    product_id = fields.UUIDField(
        required=True,
        binary=False,
        default=uuid.uuid4,
        unique=True
    )
    sku = fields.StringField(required=True, unique=True, max_length=50)

    # Basic product information
    name = fields.StringField(required=True, max_length=200)
    description = fields.StringField(max_length=1000)
    short_description = fields.StringField(max_length=200)

    # Pricing
    price = fields.DecimalField(required=True, precision=2, min_value=0)
    compare_price = fields.DecimalField(precision=2, min_value=0)
    cost_price = fields.DecimalField(precision=2, min_value=0)

    # Inventory
    inventory_quantity = fields.IntField(default=0, min_value=0)
    track_inventory = fields.BooleanField(default=True)
    allow_backorder = fields.BooleanField(default=False)

    # Product status
    status = fields.StringField(
        choices=['active', 'draft', 'archived'],
        default='draft'
    )

    # Categories and tags
    category = fields.StringField(max_length=100)
    subcategory = fields.StringField(max_length=100)
    tags = fields.ListField(fields.StringField(), default=list)

    # Product variants
    options = fields.DictField(default=dict)  # Size, color, etc.
    variants = fields.ListField(fields.DictField(), default=list)

    # Media
    images = fields.ListField(fields.URLField(), default=list)
    featured_image = fields.URLField()

    # SEO
    meta_title = fields.StringField(max_length=200)
    meta_description = fields.StringField(max_length=500)
    slug = fields.StringField(max_length=200)

    # Product owner
    created_by = fields.ReferenceField(User, reverse_delete_rule=fields.NULLIFY)

    # Analytics
    view_count = fields.IntField(default=0)
    purchase_count = fields.IntField(default=0)

    meta = {
        'collection': 'products',
        'indexes': [
            'sku',
            'product_id',
            'status',
            'category',
            ('status', 'created_at'),
            ('category', 'subcategory'),
        ],
        'ordering': ['-created_at'],
    }

    def __str__(self) -> str:
        return f"{self.name} ({self.sku})"

    def clean(self):
        """Validate product data."""
        super().clean()

        # Validate SKU format
        if not self.sku or len(self.sku) < 3:
            raise ValidationError('SKU is required and must be at least 3 characters')

        # Validate pricing
        if self.compare_price and self.compare_price < self.price:
            raise ValidationError('Compare price must be greater than or equal to regular price')

    @classmethod
    def create_product(cls, sku: str, name: str, price: float, **kwargs) -> 'Product':
        """
        Create a new product.

        Args:
            sku: Product SKU
            name: Product name
            price: Product price
            **kwargs: Additional product fields

        Returns:
            Product instance
        """
        # Check if product already exists
        if cls.objects(sku=sku).first():
            raise ValidationError(f'Product with SKU {sku} already exists')

        # Generate slug from name if not provided
        if not kwargs.get('slug'):
            kwargs['slug'] = name.lower().replace(' ', '-').strip()

        return cls(
            sku=sku.upper().strip(),
            name=name.strip(),
            price=price,
            **kwargs
        )

    def update_inventory(self, quantity_change: int):
        """
        Update product inventory quantity.

        Args:
            quantity_change: Change in quantity (positive or negative)
        """
        if not self.track_inventory:
            return

        new_quantity = self.inventory_quantity + quantity_change
        if new_quantity < 0:
            if not self.allow_backorder:
                raise ValidationError('Insufficient inventory')
            new_quantity = 0

        self.inventory_quantity = new_quantity
        self.save()

    def increment_view_count(self):
        """Increment product view count."""
        self.view_count += 1
        self.save()

    def increment_purchase_count(self):
        """Increment product purchase count."""
        self.purchase_count += 1
        self.save()

    def is_in_stock(self) -> bool:
        """Check if product is in stock."""
        if not self.track_inventory:
            return True
        return self.inventory_quantity > 0 or self.allow_backorder

    def get_display_price(self) -> str:
        """Get formatted display price."""
        return f"${self.price:.2f}"

    def is_on_sale(self) -> bool:
        """Check if product is on sale."""
        return self.compare_price and self.compare_price > self.price

    def get_discount_percentage(self) -> float:
        """Calculate discount percentage."""
        if not self.is_on_sale():
            return 0.0
        return ((self.compare_price - self.price) / self.compare_price) * 100

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert product to dictionary representation.

        Returns:
            Dictionary representation of product
        """
        return {
            'product_id': str(self.product_id),
            'sku': self.sku,
            'name': self.name,
            'description': self.description,
            'short_description': self.short_description,
            'price': float(self.price),
            'compare_price': float(self.compare_price) if self.compare_price else None,
            'display_price': self.get_display_price(),
            'is_on_sale': self.is_on_sale(),
            'discount_percentage': self.get_discount_percentage(),
            'inventory_quantity': self.inventory_quantity,
            'is_in_stock': self.is_in_stock(),
            'status': self.status,
            'category': self.category,
            'subcategory': self.subcategory,
            'tags': self.tags,
            'images': self.images,
            'featured_image': self.featured_image,
            'view_count': self.view_count,
            'purchase_count': self.purchase_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }


# Signal handlers
def pre_save_handler(sender, document, **kwargs):
    """Pre-save signal handler for models."""
    if hasattr(document, 'clean'):
        document.clean()


def post_save_handler(sender, document, created, **kwargs):
    """Post-save signal handler for models."""
    if created:
        print(f"Created new {sender.__name__}: {document}")
    else:
        print(f"Updated {sender.__name__}: {document}")


# Register signal handlers
signals.pre_save.connect(pre_save_handler)
signals.post_save.connect(post_save_handler)