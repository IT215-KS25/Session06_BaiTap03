from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, field_validator
from typing import Literal

app = FastAPI()

rooms = [
    {"id": 1, "code": "R101", "name": "Room 101", "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102", "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103", "capacity": 40, "status": "MAINTENANCE"}
]

room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]


class RoomManager(BaseModel):
    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    capacity: int = Field(gt=0)
    status: Literal["AVAILABLE", "IN_USE", "MAINTENANCE"]

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if not value.strip():
            raise ValueError("name không được rỗng")
        return value


class RoomBookingManager(BaseModel):
    room_id: int
    class_name: str = Field(min_length=1)
    student_count: int = Field(gt=0)
    date: str = Field(min_length=1)
    slot: Literal["MORNING", "AFTERNOON", "EVENING"]

    @field_validator("class_name")
    @classmethod
    def validate_class_name(cls, value):
        if not value.strip():
            raise ValueError("class_name không được rỗng")
        return value


@app.get("/rooms", tags=["Rooms"], status_code=status.HTTP_200_OK)
def get_room(
    keyword: str | None = None,
    status_filter: str | None = None,
    min_capacity: int | None = None
):
    result = rooms

    if keyword:
        result = [
            r for r in result
            if keyword.lower() in r["code"].lower() or keyword.lower() in r["name"].lower()
        ]

    if status_filter:
        result = [r for r in result if r["status"] == status_filter]

    if min_capacity is not None:
        result = [r for r in result if r["capacity"] >= min_capacity]

    return {
        "status": "success",
        "message": "Lấy danh sách phòng học thành công",
        "data": result
    }


@app.get("/rooms/{room_id}", tags=["Rooms"], status_code=status.HTTP_200_OK)
def get_room_detail(room_id: int):
    result_room = [r for r in rooms if r["id"] == room_id]

    if not result_room:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")

    return {
        "status": "success",
        "message": "Lấy phòng học thành công",
        "data": result_room[0]
    }


@app.post("/rooms", tags=["Rooms"], status_code=status.HTTP_201_CREATED)
def create_new_room(room: RoomManager):
    exists_code = [r for r in rooms if r["code"] == room.code]
    if exists_code:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Code already exists")

    new_room = {
        "id": len(rooms) + 1,
        "code": room.code,
        "name": room.name,
        "capacity": room.capacity,
        "status": room.status
    }

    rooms.append(new_room)

    return {
        "status": "success",
        "message": "Tạo phòng học mới thành công",
        "data": new_room
    }


@app.put("/rooms/{room_id}", tags=["Rooms"], status_code=status.HTTP_200_OK)
def update_room(room_id: int, room: RoomManager):
    exists_code = [r for r in rooms if r["code"] == room.code and r["id"] != room_id]
    if exists_code:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Code already exists")

    for r in rooms:
        if r["id"] == room_id:
            r["code"] = room.code
            r["name"] = room.name
            r["capacity"] = room.capacity
            r["status"] = room.status

            return {
                "status": "success",
                "message": "Cập nhật phòng học thành công",
                "data": r
            }
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")


@app.delete("/rooms/{room_id}", tags=["Rooms"], status_code=status.HTTP_200_OK)
def delete_room(room_id: int):
    for r in rooms:
        if r["id"] == room_id:
            rooms.remove(r)

            return {
                "status": "success",
                "message": "Xóa phòng học thành công",
            }
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")


@app.get("/room-bookings", tags=["Room Bookings"], status_code=status.HTTP_200_OK)
def get_room_booking():
    return {
        "status": "success",
        "message": "Lấy danh sách lịch đặt phòng thành công",
        "data": room_bookings
    }


@app.post("/room-bookings", tags=["Room Bookings"], status_code=status.HTTP_201_CREATED)
def create_new_room_booking(booking: RoomBookingManager):
    exists_room = [r for r in rooms if r["id"].lower() == booking.room_id.lower()]
    if not exists_room:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")

    room = exists_room[0]

    if room["status"] != "AVAILABLE":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Room is not available")

    if booking.student_count > room["capacity"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Student count exceeds room capacity")

    exists_schedule = [
        b for b in room_bookings
        if b["room_id"] == booking.room_id and b["date"] == booking.date and b["slot"] == booking.slot
    ]
    if exists_schedule:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Room already booked for this date and slot")

    new_booking = {
        "id": len(room_bookings) + 1,
        "room_id": booking.room_id,
        "class_name": booking.class_name,
        "student_count": booking.student_count,
        "date": booking.date,
        "slot": booking.slot
    }

    room_bookings.append(new_booking)

    return {
        "status": "success",
        "message": "Đặt lịch sử dụng phòng thành công",
        "data": new_booking
    }