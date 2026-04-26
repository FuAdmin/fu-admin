export interface NoticeModel {
  id: number;
  title: string;
  content: string;
  notice_type: number;
  is_read: boolean;
  user: number;
  extra: string;
  color: string;
  remark: string;
  create_datetime: string;
  update_datetime: string;
  creator: number;
  modifier: string;
  belong_dept: number;
  sort: number;
}

export interface NoticeListItem {
  id: string;
  avatar: string;
  title: string;
  titleDelete?: boolean;
  datetime: string;
  type: string;
  read?: boolean;
  description: string;
  clickClose?: boolean;
  extra?: string;
  color?: string;
}

export interface NoticeTabItem {
  key: string;
  name: string;
  list: NoticeListItem[];
  unreadlist?: NoticeListItem[];
}

export interface UnreadCountModel {
  count: number;
}

export interface MarkReadParams {
  notice_ids: number[];
}
