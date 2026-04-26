import { defHttp } from '/@/utils/http/axios';
import { NoticeModel, UnreadCountModel, MarkReadParams } from './model/noticeModel';

enum Api {
  NoticeList = '/api/system/notice',
  NoticeMyList = '/api/system/notice/my/list',
  NoticeUnreadCount = '/api/system/notice/my/unread/count',
  NoticeMarkRead = '/api/system/notice/mark/read',
  NoticeMarkAllRead = '/api/system/notice/mark/read/all',
  NoticeMarkBatchRead = '/api/system/notice/mark/read/batch',
}

export function getNoticeList(params?: Recordable) {
  return defHttp.get<NoticeModel[]>({
    url: Api.NoticeList,
    params,
  });
}

export function getMyNoticeList(params?: { notice_type?: number; is_read?: boolean }) {
  return defHttp.get<NoticeModel[]>({
    url: Api.NoticeMyList,
    params,
  });
}

export function getUnreadCount() {
  return defHttp.get<UnreadCountModel>({
    url: Api.NoticeUnreadCount,
  });
}

export function markNoticeRead(noticeId: number) {
  return defHttp.put<{ success: boolean }>({
    url: `${Api.NoticeMarkRead}/${noticeId}`,
  });
}

export function markAllNoticeRead() {
  return defHttp.put<{ success: boolean }>({
    url: Api.NoticeMarkAllRead,
  });
}

export function markBatchNoticeRead(params: MarkReadParams) {
  return defHttp.put<{ success: boolean }>({
    url: Api.NoticeMarkBatchRead,
    params,
  });
}

export function createNotice(data: Partial<NoticeModel>) {
  return defHttp.post<NoticeModel>({
    url: Api.NoticeList,
    params: data,
  });
}

export function updateNotice(noticeId: number, data: Partial<NoticeModel>) {
  return defHttp.put<NoticeModel>({
    url: `${Api.NoticeList}/${noticeId}`,
    params: data,
  });
}

export function deleteNotice(noticeId: number) {
  return defHttp.delete<{ success: boolean }>({
    url: `${Api.NoticeList}/${noticeId}`,
  });
}
