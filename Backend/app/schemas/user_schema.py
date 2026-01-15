from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional
from datetime import datetime

# אנו מניחים שהקובץ utils/validators.py קיים בנתיב הזה
from app.utils.validators import validate_password_strength, validate_israeli_phone


# --- Base Schema ---
class UserBase(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str

    # ולידציה לשמות: מוודא שאין מספרים בשם ומתקן אותיות גדולות
    @field_validator('first_name', 'last_name')
    @classmethod
    def validate_name_content(cls, v: str):
        # בדיקה שהשם מכיל רק אותיות (ללא מספרים או סימנים)
        # הערה: אם אתה רוצה לאפשר מקף (כמו "בן-גוריון"), צריך לשנות את הבדיקה הזו
        if not v.isalpha():
            raise ValueError("Name must contain only alphabetic characters")

        if len(v) < 2:
            raise ValueError("Name must be at least 2 characters long")

        return v.title()  # מתקן אוטומטית: "yossi" -> "Yossi"


# --- Create Schema ---
class UserCreate(UserBase):
    # הסרנו את ה-Field(min_length) כי הולידציה שלנו ב-utils יותר חזקה ומדויקת
    password: str

    @field_validator('password')
    @classmethod
    def validate_password_complexity(cls, v: str):
        if not validate_password_strength(v):
            raise ValueError(
                "Password is too weak. Must contain: 8+ chars, uppercase, lowercase, number, special char."
            )
        return v


# --- Update Schema ---
class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None
    password: Optional[str] = None

    # ולידציה לטלפון (רק אם המשתמש שלח אותו)
    @field_validator('phone_number')
    @classmethod
    def validate_phone(cls, v: Optional[str]):
        if v is None:
            return v
        if not validate_israeli_phone(v):
            raise ValueError("Phone number must be a valid Israeli mobile number (05X-XXXXXXX)")
        return v

    # ולידציה לסיסמה בעדכון (רק אם המשתמש שלח אותה)
    @field_validator('password')
    @classmethod
    def validate_password_complexity(cls, v: Optional[str]):
        if v is None:
            return v
        if not validate_password_strength(v):
            raise ValueError(
                "Password is too weak. Must contain: 8+ chars, uppercase, lowercase, number, special char."
            )
        return v

    # ולידציה לשמות בעדכון
    @field_validator('first_name', 'last_name')
    @classmethod
    def validate_name_content(cls, v: Optional[str]):
        if v is None:
            return v
        if not v.isalpha():
            raise ValueError("Name must contain only alphabetic characters")
        return v.title()


# --- Response Schema ---
class UserResponse(BaseModel):
    id: int
    # מחזירים את השדות הבסיסיים כדי שהפרונט ידע מי נוצר
    email: EmailStr
    first_name: str
    last_name: str
    created_at: datetime

    # Config חייב להיות בתוך המחלקה
    class Config:
        from_attributes = True