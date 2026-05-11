"""
All Pydantic v2 schemas for the NoPerson API.
"""

from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List, Any
from datetime import datetime, date


# ============================================================
# Auth schemas
# ============================================================

class LoginDTO(BaseModel):
    phone: str = ""
    password: Optional[str] = None
    code: Optional[str] = None
    role: str = "farmer"
    username: Optional[str] = None  # admin uses username, others use phone


class RegisterDTO(BaseModel):
    phone: str
    password: str
    role: str
    real_name: Optional[str] = None


class LoginResponseVO(BaseModel):
    token: str
    user_id: int
    role_type: int
    real_name: Optional[str] = None
    avatar: Optional[str] = None


# ============================================================
# User schemas
# ============================================================

class UserInfoVO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    username: Optional[str] = None
    real_name: Optional[str] = None
    phone: Optional[str] = None
    role_type: Optional[int] = None
    avatar: Optional[str] = None
    address: Optional[str] = None
    planting_type: Optional[str] = None
    balance: Optional[float] = None
    status: Optional[int] = None
    create_time: Optional[datetime] = None


class UserInfoUpdateDTO(BaseModel):
    real_name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    planting_type: Optional[str] = None
    avatar: Optional[str] = None


class BalanceUpdateDTO(BaseModel):
    amount: float


class UserQueryDTO(BaseModel):
    page_num: int = 1
    page_size: int = 10
    keyword: Optional[str] = None
    role_type: Optional[int] = None
    status: Optional[int] = None


# ============================================================
# Flyer schemas
# ============================================================

class FlyerUpdateDTO(BaseModel):
    introduction: Optional[str] = None
    license_type: Optional[str] = None
    license_no: Optional[str] = None
    insurance_no: Optional[str] = None
    skill_level: Optional[str] = None
    location: Optional[str] = None
    price_per_acre: Optional[float] = None
    experience: Optional[str] = None


class FlyerQualificationDTO(BaseModel):
    license_type: str
    license_no: str
    license_url: str = ""
    insurance_no: str
    insurance_url: str = ""
    skill_level: str


class FlyerVO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    flyer_id: Optional[int] = None
    user_id: Optional[int] = None
    user_name: Optional[str] = None
    introduction: Optional[str] = None
    license_type: Optional[str] = None
    license_no: Optional[str] = None
    skill_level: Optional[str] = None
    location: Optional[str] = None
    reputation: Optional[float] = None
    price_per_acre: Optional[float] = None
    is_free: Optional[bool] = None
    audit_status: Optional[int] = None
    avatar: Optional[str] = None
    experience: Optional[str] = None
    credit_score: Optional[float] = None
    total_score: Optional[int] = None
    star_level: Optional[int] = None
    evaluation_count: Optional[int] = None
    positive_rate: Optional[float] = None


# ============================================================
# Owner schemas
# ============================================================

class OwnerQualificationDTO(BaseModel):
    real_name: str
    license_type: str
    license_number: str
    license_urls: str = ""


class OwnerInfoVO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: Optional[int] = None
    user_id: Optional[int] = None
    real_name: Optional[str] = None
    license_type: Optional[str] = None
    license_number: Optional[str] = None
    device_total: Optional[int] = None
    available_device_count: Optional[int] = None
    credit_score: Optional[float] = None
    common_area: Optional[str] = None
    audit_status: Optional[int] = None
    avatar: Optional[str] = None


# ============================================================
# Device schemas
# ============================================================

class DeviceDetailVO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    device_id: Optional[int] = None
    owner_id: Optional[int] = None
    flyer_id: Optional[int] = None
    model: Optional[str] = None
    device_name: Optional[str] = None
    device_no: Optional[str] = None
    brand: Optional[str] = None
    status: Optional[int] = None
    max_load: Optional[float] = None
    endurance: Optional[float] = None
    picture: Optional[str] = None
    rental_status: Optional[int] = None
    manufacturer: Optional[str] = None
    purchase_time: Optional[date] = None


class DeviceMaintainDTO(BaseModel):
    device_id: int
    maintain_type: Optional[str] = None
    fault_description: Optional[str] = None
    maintain_content: Optional[str] = None
    cost: Optional[float] = None
    replace_parts: Optional[str] = None


class DeviceMaintainVO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    record_id: Optional[int] = None
    device_id: Optional[int] = None
    operator_id: Optional[int] = None
    maintain_type: Optional[str] = None
    fault_description: Optional[str] = None
    maintain_content: Optional[str] = None
    cost: Optional[float] = None
    maintain_time: Optional[datetime] = None
    status: Optional[int] = None


# ============================================================
# Demand schemas
# ============================================================

class OrderDemandDTO(BaseModel):
    order_type: int
    land_name: Optional[str] = None
    land_boundary: Optional[str] = None
    crop_type: Optional[str] = None
    pest_type: Optional[str] = None
    inspection_purpose: Optional[str] = None
    expected_resolution: Optional[str] = None
    land_location: Optional[str] = None
    land_area: Optional[float] = None
    expected_time: Optional[str] = None
    budget: Optional[float] = None


class DemandVO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    demand_id: Optional[int] = None
    farmer_id: Optional[int] = None
    flyer_id: Optional[int] = None
    order_type: Optional[int] = None
    land_name: Optional[str] = None
    crop_type: Optional[str] = None
    pest_type: Optional[str] = None
    land_area: Optional[float] = None
    budget: Optional[float] = None
    status: Optional[int] = None
    create_time: Optional[datetime] = None


class InspectionDemandDTO(BaseModel):
    land_name: Optional[str] = None
    land_boundary: Optional[str] = None
    expected_resolution: Optional[str] = None
    expected_time: Optional[str] = None
    budget: Optional[float] = None


# ============================================================
# Payment schemas
# ============================================================

class PaymentDTO(BaseModel):
    order_type: int
    order_id: int
    amount: float
    payment_method: Optional[str] = None


# ============================================================
# Message schemas
# ============================================================

class MessageDTO(BaseModel):
    conversation_id: Optional[str] = None
    receiver_id: int
    message_type: int = 1
    content: str
    related_order_id: Optional[int] = None


class MessageVO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    message_id: Optional[int] = None
    conversation_id: Optional[str] = None
    sender_id: Optional[int] = None
    receiver_id: Optional[int] = None
    message_type: Optional[int] = None
    content: Optional[str] = None
    is_read: Optional[int] = None
    create_time: Optional[datetime] = None


# ============================================================
# Evaluation schemas
# ============================================================

class EvaluationDTO(BaseModel):
    order_id: int
    score: int
    content: Optional[str] = None
    evaluatee_id: int
    evaluatee_role: str


# ============================================================
# Notification schemas
# ============================================================

class NotificationDTO(BaseModel):
    notification_id: Optional[int] = None
    user_id: Optional[int] = None
    title: str
    content: str
    notify_type: Optional[int] = None
    related_id: Optional[int] = None
    is_read: Optional[int] = None


# ============================================================
# Feedback schemas
# ============================================================

class FeedbackCreateDTO(BaseModel):
    feedback_type: Optional[str] = None
    feedback_content: str
    feedback_images: Optional[str] = None
    flyer_id: Optional[int] = None
    flyer_name: Optional[str] = None


# ============================================================
# Admin / Audit schemas
# ============================================================

class AuditDTO(BaseModel):
    user_id: Optional[int] = None
    id: Optional[int] = None
    audit_status: int
    reject_reason: Optional[str] = None


# ============================================================
# Banner schemas
# ============================================================

class BannerCreateDTO(BaseModel):
    title: str
    image_url: str
    type: Optional[int] = None
    sort: Optional[int] = None
    status: Optional[int] = None


class BannerVO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: Optional[int] = None
    title: Optional[str] = None
    image_url: Optional[str] = None
    target_url: Optional[str] = None
    type: Optional[str] = None
    sort: Optional[int] = None
    status: Optional[int] = None
    create_time: Optional[datetime] = None


# ============================================================
# Generic / Pagination
# ============================================================

class PageResult(BaseModel):
    items: List[Any] = []
    total: int = 0
    page_num: int = 1
    page_size: int = 10


# ============================================================
# AI schemas
# ============================================================

class AiDiagnoseRequest(BaseModel):
    crop_type: str
    image_url: str


class AiDiagnosisHistoryVO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: Optional[int] = None
    user_id: Optional[int] = None
    crop_type: Optional[str] = None
    image_url: Optional[str] = None
    disease_name: Optional[str] = None
    confidence: Optional[float] = None
    recommended_pesticide: Optional[str] = None
    control_measures: Optional[str] = None
    create_time: Optional[datetime] = None
