"""SQLAlchemy 2.0 ORM models for all database tables."""

from sqlalchemy import (
    BigInteger, Integer, String, Float, Text, DateTime, Date, Numeric, ForeignKey, func,
)
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime, date
from typing import Optional
from app.database import Base


# ---------------------------------------------------------------------------
# 1. SysUser
# ---------------------------------------------------------------------------
class SysUser(Base):
    __tablename__ = "sys_user"

    user_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    real_name: Mapped[Optional[str]] = mapped_column(String(50))
    phone: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    role_type: Mapped[int] = mapped_column(Integer, nullable=False)
    audit_status: Mapped[int] = mapped_column(Integer, default=0)
    avatar: Mapped[Optional[str]] = mapped_column(String(255))
    address: Mapped[Optional[str]] = mapped_column(String(255))
    planting_type: Mapped[Optional[str]] = mapped_column(String(50))
    balance: Mapped[float] = mapped_column(Float, default=0)
    status: Mapped[int] = mapped_column(Integer, default=1)
    is_deleted: Mapped[int] = mapped_column(Integer, default=0)
    create_time: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    last_login_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 2. SysAdmin
# ---------------------------------------------------------------------------
class SysAdmin(Base):
    __tablename__ = "sys_admin"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(20))
    status: Mapped[int] = mapped_column(Integer, default=1)
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    last_login_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 3. UserOwner
# ---------------------------------------------------------------------------
class UserOwner(Base):
    __tablename__ = "user_owner"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("sys_user.user_id"), nullable=False)
    real_name: Mapped[Optional[str]] = mapped_column(String(50))
    license_type: Mapped[Optional[str]] = mapped_column(String(50))
    license_number: Mapped[Optional[str]] = mapped_column(String(50))
    license_urls: Mapped[Optional[str]] = mapped_column(Text)
    device_total: Mapped[int] = mapped_column(Integer, default=0)
    available_device_count: Mapped[int] = mapped_column(Integer, default=0)
    credit_score: Mapped[int] = mapped_column(Integer, default=100)
    common_area: Mapped[Optional[str]] = mapped_column(String(255))
    audit_status: Mapped[int] = mapped_column(Integer, default=0)
    auditor_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    audit_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    reject_reason: Mapped[Optional[str]] = mapped_column(String(255))
    is_deleted: Mapped[int] = mapped_column(Integer, default=0)
    avatar: Mapped[Optional[str]] = mapped_column(String(255))
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 4. UserFlyer
# ---------------------------------------------------------------------------
class UserFlyer(Base):
    __tablename__ = "user_flyer"

    flyer_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("sys_user.user_id"), unique=True, nullable=False)
    user_name: Mapped[Optional[str]] = mapped_column(String(50))
    introduction: Mapped[Optional[str]] = mapped_column(String(255))
    license_type: Mapped[Optional[str]] = mapped_column(String(50))
    license_no: Mapped[Optional[str]] = mapped_column(String(50))
    license_url: Mapped[Optional[str]] = mapped_column(String(255))
    insurance_no: Mapped[Optional[str]] = mapped_column(String(50))
    insurance_url: Mapped[Optional[str]] = mapped_column(String(255))
    skill_level: Mapped[Optional[str]] = mapped_column(String(50))
    location: Mapped[Optional[str]] = mapped_column(String(100))
    reputation: Mapped[float] = mapped_column(Numeric(5, 2), default=50.00)
    price_per_acre: Mapped[float] = mapped_column(Numeric(10, 2), default=100.00)
    is_free: Mapped[int] = mapped_column(Integer, default=1)
    audit_status: Mapped[int] = mapped_column(Integer, default=0)
    audit_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    audit_result: Mapped[Optional[str]] = mapped_column(String(255))
    audit_remark: Mapped[Optional[str]] = mapped_column(String(500))
    qualifications: Mapped[Optional[str]] = mapped_column(Text)
    credit_score: Mapped[int] = mapped_column(Integer, default=100)
    completed_orders: Mapped[int] = mapped_column(Integer, default=0)
    total_score: Mapped[float] = mapped_column(Numeric(3, 2), default=0.00)
    star_level: Mapped[int] = mapped_column(Integer, default=0)
    evaluation_count: Mapped[int] = mapped_column(Integer, default=0)
    positive_rate: Mapped[float] = mapped_column(Numeric(5, 2), default=0.00)
    complaint_count: Mapped[int] = mapped_column(Integer, default=0)
    credit_status: Mapped[int] = mapped_column(Integer, default=0)
    avatar: Mapped[Optional[str]] = mapped_column(String(255))
    experience: Mapped[Optional[str]] = mapped_column(String(255))
    is_deleted: Mapped[int] = mapped_column(Integer, default=0)
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 5. DroneDevice
# ---------------------------------------------------------------------------
class DroneDevice(Base):
    __tablename__ = "drone_device"

    device_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    flyer_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    model: Mapped[Optional[str]] = mapped_column(String(50))
    device_name: Mapped[Optional[str]] = mapped_column(String(100))
    device_no: Mapped[Optional[str]] = mapped_column(String(50), unique=True)
    brand: Mapped[Optional[str]] = mapped_column(String(50))
    status: Mapped[int] = mapped_column(Integer, default=1)
    max_load: Mapped[Optional[float]] = mapped_column(Numeric(8, 2))
    endurance: Mapped[Optional[str]] = mapped_column(String(255))
    purchase_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    last_maintain_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    insurance_expire_time: Mapped[Optional[date]] = mapped_column(Date)
    manufacturer: Mapped[Optional[str]] = mapped_column(String(255))
    picture: Mapped[Optional[str]] = mapped_column(String(255))
    rental_status: Mapped[int] = mapped_column(Integer, default=0)
    working_hours: Mapped[float] = mapped_column(Numeric(10, 2), default=0.00)
    is_deleted: Mapped[int] = mapped_column(Integer, default=0)
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 6. DeviceRental
# ---------------------------------------------------------------------------
class DeviceRental(Base):
    __tablename__ = "device_rental"

    rental_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    device_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    flyer_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    rental_start_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    rental_end_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    rental_status: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    rental_amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    payment_status: Mapped[int] = mapped_column(Integer, nullable=False)
    payment_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    remark: Mapped[Optional[str]] = mapped_column(String(255))
    create_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 7. DeviceMaintainRecord
# ---------------------------------------------------------------------------
class DeviceMaintainRecord(Base):
    __tablename__ = "device_maintain_record"

    record_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    device_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    operator_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    maintain_type: Mapped[Optional[int]] = mapped_column(Integer)
    fault_description: Mapped[Optional[str]] = mapped_column(String(1000))
    maintain_content: Mapped[Optional[str]] = mapped_column(String(1000))
    cost: Mapped[Optional[float]] = mapped_column(Numeric(10, 2))
    replace_parts: Mapped[Optional[str]] = mapped_column(String(500))
    maintain_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    status: Mapped[int] = mapped_column(Integer, default=0)
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 8. DeviceOperateLog
# ---------------------------------------------------------------------------
class DeviceOperateLog(Base):
    __tablename__ = "t_device_operate_log"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    device_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    operator_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    before_status: Mapped[Optional[int]] = mapped_column(Integer)
    after_status: Mapped[Optional[int]] = mapped_column(Integer)
    operate_type: Mapped[Optional[int]] = mapped_column(Integer)
    remark: Mapped[Optional[str]] = mapped_column(String(1000))
    operate_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    operate_ip: Mapped[Optional[str]] = mapped_column(String(50))


# ---------------------------------------------------------------------------
# 9. DeviceActivity
# ---------------------------------------------------------------------------
class DeviceActivity(Base):
    __tablename__ = "device_activity"

    activity_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    device_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    activity_type: Mapped[int] = mapped_column(Integer, nullable=False)
    activity_desc: Mapped[Optional[str]] = mapped_column(String(500))
    operator_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    operator_name: Mapped[Optional[str]] = mapped_column(String(50))
    before_status: Mapped[Optional[int]] = mapped_column(Integer)
    after_status: Mapped[Optional[int]] = mapped_column(Integer)
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 10. OrderDemand (table: demand)
# ---------------------------------------------------------------------------
class OrderDemand(Base):
    __tablename__ = "demand"

    demand_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    farmer_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    flyer_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    report_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    device_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    land_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    land_name: Mapped[Optional[str]] = mapped_column(String(100))
    land_boundary: Mapped[Optional[str]] = mapped_column(String(1000))
    crop_type: Mapped[Optional[str]] = mapped_column(String(50))
    pest_type: Mapped[Optional[str]] = mapped_column(String(50))
    inspection_purpose: Mapped[Optional[str]] = mapped_column(String(255))
    expected_resolution: Mapped[Optional[str]] = mapped_column(String(50))
    land_location: Mapped[Optional[str]] = mapped_column(String(255))
    land_area: Mapped[Optional[int]] = mapped_column(BigInteger)
    expected_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    budget: Mapped[Optional[float]] = mapped_column(Numeric(10, 2))
    status: Mapped[int] = mapped_column(Integer, default=0)
    accept_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    start_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    complete_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    cancel_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    cancel_reason: Mapped[Optional[str]] = mapped_column(String(255))
    order_type: Mapped[Optional[int]] = mapped_column(Integer)
    payment_amount: Mapped[Optional[float]] = mapped_column(Float)
    payment_status: Mapped[int] = mapped_column(Integer, default=0)
    payment_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    payment_method: Mapped[Optional[str]] = mapped_column(String(50))
    payment_record_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 11. InspectionOrder (table: inspection_order)
# ---------------------------------------------------------------------------
class InspectionOrder(Base):
    __tablename__ = "inspection_order"

    order_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    farmer_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    flyer_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    land_name: Mapped[Optional[str]] = mapped_column(String(100))
    land_boundary: Mapped[Optional[str]] = mapped_column(Text)
    expected_resolution: Mapped[Optional[str]] = mapped_column(String(50))
    expected_time: Mapped[Optional[date]] = mapped_column(Date)
    budget: Mapped[Optional[float]] = mapped_column(Float)
    status: Mapped[int] = mapped_column(Integer, default=0)
    device_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    accept_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    start_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    complete_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    cancel_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    cancel_reason: Mapped[Optional[str]] = mapped_column(String(255))
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 12. InspectionReport (table: inspection_report)
# ---------------------------------------------------------------------------
class InspectionReport(Base):
    __tablename__ = "inspection_report"

    report_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    flyer_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    land_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    land_name: Mapped[Optional[str]] = mapped_column(String(100))
    land_boundary: Mapped[Optional[str]] = mapped_column(Text)
    orthophoto_url: Mapped[Optional[str]] = mapped_column(String(500))
    ndvi_url: Mapped[Optional[str]] = mapped_column(String(500))
    pest_heatmap_url: Mapped[Optional[str]] = mapped_column(String(500))
    land_area: Mapped[Optional[float]] = mapped_column(Float)
    crop_type: Mapped[Optional[str]] = mapped_column(String(50))
    pest_type: Mapped[Optional[str]] = mapped_column(String(50))
    pest_severity: Mapped[Optional[str]] = mapped_column(String(20))
    pest_suggestion: Mapped[Optional[str]] = mapped_column(Text)
    inspection_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(String(20), default="DRAFT")
    confirm_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    is_deleted: Mapped[int] = mapped_column(Integer, default=0)


# ---------------------------------------------------------------------------
# 13. EvaluationRecord (table: evaluation_record)
# ---------------------------------------------------------------------------
class EvaluationRecord(Base):
    __tablename__ = "evaluation_record"

    evaluation_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    order_type: Mapped[Optional[str]] = mapped_column(String(50))
    order_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    evaluator_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    evaluatee_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[Optional[str]] = mapped_column(String(1000))
    evaluatee_role: Mapped[int] = mapped_column(Integer, nullable=False)
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 14. FlyerEvaluation (table: flyer_evaluation)
# ---------------------------------------------------------------------------
class FlyerEvaluation(Base):
    __tablename__ = "flyer_evaluation"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    flyer_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    farmer_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    score_quality: Mapped[int] = mapped_column(Integer, nullable=False)
    score_punctuality: Mapped[int] = mapped_column(Integer, nullable=False)
    score_attitude: Mapped[int] = mapped_column(Integer, nullable=False)
    score_efficiency: Mapped[int] = mapped_column(Integer, nullable=False)
    comment: Mapped[Optional[str]] = mapped_column(String(500))
    created_at: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 15. FlyerComplaint (table: flyer_complaint)
# ---------------------------------------------------------------------------
class FlyerComplaint(Base):
    __tablename__ = "flyer_complaint"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    reporter_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    target_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    reason: Mapped[Optional[str]] = mapped_column(String(255))
    status: Mapped[int] = mapped_column(Integer, default=0)
    result: Mapped[Optional[str]] = mapped_column(String(255))
    created_at: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 16. DemandFeedback (table: demand_feedback)
# ---------------------------------------------------------------------------
class DemandFeedback(Base):
    __tablename__ = "demand_feedback"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    demand_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    farmer_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    farmer_name: Mapped[Optional[str]] = mapped_column(String(100))
    flyer_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    flyer_name: Mapped[Optional[str]] = mapped_column(String(100))
    feedback_type: Mapped[Optional[str]] = mapped_column(String(50))
    feedback_content: Mapped[Optional[str]] = mapped_column(Text)
    feedback_images: Mapped[Optional[str]] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default="pending")
    admin_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    admin_name: Mapped[Optional[str]] = mapped_column(String(50))
    audit_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    audit_remark: Mapped[Optional[str]] = mapped_column(Text)
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 17. Message (table: message)
# ---------------------------------------------------------------------------
class Message(Base):
    __tablename__ = "message"

    message_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    conversation_id: Mapped[str] = mapped_column(String(100), nullable=False)
    sender_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    receiver_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    message_type: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[Optional[str]] = mapped_column(String(2000))
    is_read: Mapped[int] = mapped_column(Integer, default=0)
    related_order_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 18. Conversation (table: conversation)
# ---------------------------------------------------------------------------
class Conversation(Base):
    __tablename__ = "conversation"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user1_id: Mapped[Optional[str]] = mapped_column(String(50))
    user2_id: Mapped[Optional[str]] = mapped_column(String(50))
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 19. Notification (table: notification)
# ---------------------------------------------------------------------------
class Notification(Base):
    __tablename__ = "notification"

    notification_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    title: Mapped[Optional[str]] = mapped_column(String(100))
    content: Mapped[Optional[str]] = mapped_column(String(2000))
    notify_type: Mapped[Optional[int]] = mapped_column(Integer)
    related_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    is_read: Mapped[int] = mapped_column(Integer, default=0)
    read_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    send_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    expire_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    is_deleted: Mapped[int] = mapped_column(Integer, default=0)


# ---------------------------------------------------------------------------
# 20. PaymentRecord (table: payment_record)
# ---------------------------------------------------------------------------
class PaymentRecord(Base):
    __tablename__ = "payment_record"

    payment_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    trade_no: Mapped[Optional[str]] = mapped_column(String(100))
    order_type: Mapped[Optional[str]] = mapped_column(String(20))
    order_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    payer_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    amount: Mapped[Optional[float]] = mapped_column(Float)
    payment_method: Mapped[Optional[str]] = mapped_column(String(20))
    transaction_id: Mapped[Optional[str]] = mapped_column(String(100))
    status: Mapped[int] = mapped_column(Integer, default=0)
    pay_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 21. PaymentOrder (table: payment_order)
# ---------------------------------------------------------------------------
class PaymentOrder(Base):
    __tablename__ = "payment_order"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    order_id: Mapped[Optional[str]] = mapped_column(String(100))
    order_type: Mapped[Optional[str]] = mapped_column(String(20))
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    payment_method: Mapped[Optional[str]] = mapped_column(String(20))
    out_trade_no: Mapped[Optional[str]] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(20), default="WAITING")
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    pay_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    refund_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 22. PaymentLog (table: payment_log)
# ---------------------------------------------------------------------------
class PaymentLog(Base):
    __tablename__ = "payment_log"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    order_id: Mapped[Optional[str]] = mapped_column(String(100))
    order_type: Mapped[Optional[str]] = mapped_column(String(20))
    amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[Optional[str]] = mapped_column(String(20))
    payment_method: Mapped[Optional[str]] = mapped_column(String(20))
    transaction_id: Mapped[Optional[str]] = mapped_column(String(100))
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    remark: Mapped[Optional[str]] = mapped_column(String(255))


# ---------------------------------------------------------------------------
# 23. SettlementRecord (table: settlement_record)
# ---------------------------------------------------------------------------
class SettlementRecord(Base):
    __tablename__ = "settlement_record"

    settlement_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    flyer_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    order_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    order_type: Mapped[Optional[str]] = mapped_column(String(20))
    order_amount: Mapped[Optional[float]] = mapped_column(Numeric(10, 2))
    platform_fee: Mapped[Optional[float]] = mapped_column(Numeric(10, 2))
    flyer_income: Mapped[Optional[float]] = mapped_column(Numeric(10, 2))
    status: Mapped[int] = mapped_column(Integer, default=0)
    settlement_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 24. TransactionRecord (table: transaction_record)
# ---------------------------------------------------------------------------
class TransactionRecord(Base):
    __tablename__ = "transaction_record"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    amount: Mapped[Optional[float]] = mapped_column(Numeric(15, 2))
    transaction_type: Mapped[Optional[str]] = mapped_column(String(20))
    status: Mapped[int] = mapped_column(Integer, default=1)
    description: Mapped[Optional[str]] = mapped_column(String(255))
    related_demand_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 25. AiDiagnosisHistory (table: ai_diagnosis_history)
# ---------------------------------------------------------------------------
class AiDiagnosisHistory(Base):
    __tablename__ = "ai_diagnosis_history"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    crop_type: Mapped[Optional[str]] = mapped_column(String(50))
    image_url: Mapped[Optional[str]] = mapped_column(String(500))
    disease_name: Mapped[Optional[str]] = mapped_column(String(100))
    confidence: Mapped[int] = mapped_column(Integer, nullable=False)
    recommended_pesticide: Mapped[Optional[str]] = mapped_column(String(255))
    control_measures: Mapped[Optional[str]] = mapped_column(Text)
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 26. Banner (table: banner)
# ---------------------------------------------------------------------------
class Banner(Base):
    __tablename__ = "banner"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    title: Mapped[Optional[str]] = mapped_column(String(100))
    image_url: Mapped[Optional[str]] = mapped_column(String(255))
    target_url: Mapped[Optional[str]] = mapped_column(String(255))
    type: Mapped[Optional[str]] = mapped_column(String(20))
    sort: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[int] = mapped_column(Integer, default=1)
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 27. FarmerFavoriteAddress (table: farmer_favorite_address)
# ---------------------------------------------------------------------------
class FarmerFavoriteAddress(Base):
    __tablename__ = "farmer_favorite_address"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    farmer_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    order_type: Mapped[int] = mapped_column(Integer, nullable=False)
    land_name: Mapped[Optional[str]] = mapped_column(String(100))
    land_boundary: Mapped[Optional[str]] = mapped_column(Text)
    crop_type: Mapped[Optional[str]] = mapped_column(String(50))
    land_location: Mapped[Optional[str]] = mapped_column(String(255))
    land_area: Mapped[Optional[int]] = mapped_column(BigInteger)
    pest_type: Mapped[Optional[str]] = mapped_column(String(50))
    inspection_purpose: Mapped[Optional[str]] = mapped_column(String(255))
    expected_resolution: Mapped[Optional[str]] = mapped_column(String(50))
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime)


# ---------------------------------------------------------------------------
# 28. SystemConfig (table: system_config)
# ---------------------------------------------------------------------------
class SystemConfig(Base):
    __tablename__ = "system_config"

    config_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    config_key: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    config_value: Mapped[Optional[str]] = mapped_column(String(500))
    config_desc: Mapped[Optional[str]] = mapped_column(String(255))
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
