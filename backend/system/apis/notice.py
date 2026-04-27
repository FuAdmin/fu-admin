from typing import List

from django.shortcuts import get_object_or_404
from ninja import Field, ModelSchema, Query, Router, Schema
from ninja.pagination import paginate
from system.models import Notice, Users, Role
from utils.fu_crud import create, delete, retrieve, update
from utils.fu_ninja import FuFilters, MyPagination
from utils.fu_response import FuResponse
from utils.usual import get_user_info_from_token

router = Router()


class Filters(FuFilters):
    title: str = Field(None, alias="title")
    notice_type: int = Field(None, alias="notice_type")
    is_read: bool = Field(None, alias="is_read")


class SchemaIn(ModelSchema):
    class Config:
        model = Notice
        model_exclude = ['id', 'user', 'create_datetime', 'update_datetime', 'creator', 'modifier', 'belong_dept']


class SchemaOut(ModelSchema):
    class Config:
        model = Notice
        model_fields = '__all__'


class MarkReadSchema(Schema):
    notice_ids: List[int] = Field(..., alias="notice_ids")


def is_admin_user(request) -> bool:
    user_info = get_user_info_from_token(request)
    user_id = user_info['id']
    user = get_object_or_404(Users, id=user_id)
    if user_info.get('is_superuser', False):
        return True
    admin_roles = user.role.filter(admin=True)
    return admin_roles.exists()


def get_current_user_id(request) -> int:
    user_info = get_user_info_from_token(request)
    return user_info['id']


@router.post("/notice", response=SchemaOut)
def create_notice(request, data: SchemaIn):
    user_id = get_current_user_id(request)
    data_dic = data.dict()
    data_dic['user_id'] = user_id
    notice = create(request, data_dic, Notice)
    return notice


@router.delete("/notice/{notice_id}")
def delete_notice(request, notice_id: int):
    user_id = get_current_user_id(request)
    notice = get_object_or_404(Notice, id=notice_id)
    if notice.user_id != user_id and not is_admin_user(request):
        return FuResponse(code=403, msg="无权限删除此消息")
    delete(notice_id, Notice)
    return {"success": True}


@router.put("/notice/{notice_id}", response=SchemaOut)
def update_notice(request, notice_id: int, payload: SchemaIn):
    user_id = get_current_user_id(request)
    notice = get_object_or_404(Notice, id=notice_id)
    if notice.user_id != user_id and not is_admin_user(request):
        return FuResponse(code=403, msg="无权限修改此消息")
    notice = update(request, notice_id, payload, Notice)
    return notice


@router.get("/notice", response=List[SchemaOut])
@paginate(MyPagination)
def list_notice(request, filters: Filters = Query(...)):
    if is_admin_user(request):
        qs = retrieve(request, Notice, filters)
    else:
        user_id = get_current_user_id(request)
        filters.user_id = user_id
        qs = retrieve(request, Notice, filters)
    return qs


@router.get("/notice/all/list", response=List[SchemaOut])
def all_list_notice(request):
    if not is_admin_user(request):
        return FuResponse(code=403, msg="仅管理员可访问此接口")
    qs = retrieve(request, Notice)
    return qs


@router.get("/notice/{notice_id}", response=SchemaOut)
def get_notice(request, notice_id: int):
    user_id = get_current_user_id(request)
    notice = get_object_or_404(Notice, id=notice_id)
    if notice.user_id != user_id and not is_admin_user(request):
        return FuResponse(code=403, msg="无权限查看此消息")
    return notice


@router.get("/notice/my/list", response=List[SchemaOut])
def list_my_notice(request, notice_type: int = None, is_read: bool = None):
    user_id = get_current_user_id(request)
    filters = Filters()
    filters.user_id = user_id
    if notice_type is not None:
        filters.notice_type = notice_type
    if is_read is not None:
        filters.is_read = is_read
    qs = retrieve(request, Notice, filters)
    return qs


@router.get("/notice/my/unread/count")
def get_my_unread_count(request):
    user_id = get_current_user_id(request)
    count = Notice.objects.filter(user_id=user_id, is_read=False).count()
    return {"count": count}


@router.put("/notice/mark/read/{notice_id}")
def mark_read(request, notice_id: int):
    user_id = get_current_user_id(request)
    notice = get_object_or_404(Notice, id=notice_id)
    if notice.user_id != user_id:
        return FuResponse(code=403, msg="无权限操作此消息")
    notice.is_read = True
    notice.save()
    return {"success": True}


@router.put("/notice/mark/read/all")
def mark_all_read(request):
    user_id = get_current_user_id(request)
    Notice.objects.filter(user_id=user_id, is_read=False).update(is_read=True)
    return {"success": True}


@router.put("/notice/mark/read/batch")
def mark_batch_read(request, data: MarkReadSchema):
    user_id = get_current_user_id(request)
    Notice.objects.filter(
        user_id=user_id,
        id__in=data.notice_ids,
        is_read=False
    ).update(is_read=True)
    return {"success": True}
