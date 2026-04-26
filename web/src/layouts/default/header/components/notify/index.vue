<template>
  <div :class="prefixCls">
    <Popover 
      v-model:open="visible" 
      title="" 
      trigger="click" 
      :overlayClassName="`${prefixCls}__overlay`"
      @openChange="handleVisibleChange"
    >
      <Badge :count="unreadCount" dot :numberStyle="numberStyle">
        <BellOutlined />
      </Badge>
      <template #content>
        <div :class="`${prefixCls}__header`">
          <span>消息通知</span>
          <a v-if="unreadCount > 0" @click="handleMarkAllRead" style="color: #1890ff; cursor: pointer;">
            全部标为已读
          </a>
        </div>
        <Tabs v-model:activeKey="activeKey">
          <TabPane v-for="item in tabListData" :key="item.key">
            <template #tab>
              {{ item.name }}
              <Badge 
                v-if="item.unreadCount > 0" 
                :count="item.unreadCount" 
                :numberStyle="{ marginLeft: '4px', backgroundColor: '#ff4d4f' }"
              />
            </template>
            <NoticeList 
              :list="item.list" 
              @title-click="handleNoticeClick" 
            />
            <div v-if="item.list.length === 0" :class="`${prefixCls}__empty`">
              暂无{{ item.name }}
            </div>
          </TabPane>
        </Tabs>
      </template>
    </Popover>
  </div>
</template>
<script lang="ts" setup>
  import { ref, computed, onMounted, watch } from 'vue';
  import { Popover, Tabs, Badge } from 'ant-design-vue';
  import { BellOutlined } from '@ant-design/icons-vue';
  import NoticeList from './NoticeList.vue';
  import { useDesign } from '/@/hooks/web/useDesign';
  import { useMessage } from '/@/hooks/web/useMessage';
  import { getMyNoticeList, getUnreadCount, markNoticeRead, markAllNoticeRead } from '/@/api/sys/notice';
  import { NoticeModel, NoticeListItem, NoticeTabItem } from '/@/api/sys/model/noticeModel';
  import { useUserStore } from '/@/store/modules/user';

  const TabPane = Tabs.TabPane;

  const { prefixCls } = useDesign('header-notify');
  const { createMessage } = useMessage();
  const userStore = useUserStore();

  const visible = ref(false);
  const activeKey = ref('0');
  const unreadCount = ref(0);
  const notices = ref<NoticeModel[]>([]);

  const numberStyle = ref({
    backgroundColor: '#ff4d4f',
  });

  const noticeTypeMap = [
    { key: '0', name: '通知', type: 0 },
    { key: '1', name: '消息', type: 1 },
    { key: '2', name: '待办', type: 2 },
  ];

  const tabListData = computed<NoticeTabItem[]>(() => {
    return noticeTypeMap.map((item) => {
      const typeNotices = notices.value.filter((n) => n.notice_type === item.type);
      const unreadTypeCount = typeNotices.filter((n) => !n.is_read).length;
      
      const list: NoticeListItem[] = typeNotices.map((n) => ({
        id: String(n.id),
        avatar: '',
        title: n.title,
        titleDelete: n.is_read,
        datetime: formatDateTime(n.create_datetime),
        type: String(n.notice_type),
        read: n.is_read,
        description: n.content || '',
        extra: n.extra || '',
        color: n.color || '',
      }));

      return {
        key: item.key,
        name: item.name,
        list,
        unreadlist: list.filter((l) => !l.read),
        unreadCount: unreadTypeCount,
      };
    });
  });

  function formatDateTime(dateStr: string): string {
    if (!dateStr) return '';
    const date = new Date(dateStr);
    const now = new Date();
    const diff = now.getTime() - date.getTime();
    
    if (diff < 60000) {
      return '刚刚';
    }
    if (diff < 3600000) {
      return `${Math.floor(diff / 60000)}分钟前`;
    }
    if (diff < 86400000) {
      return `${Math.floor(diff / 3600000)}小时前`;
    }
    if (diff < 604800000) {
      return `${Math.floor(diff / 86400000)}天前`;
    }
    
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    const hour = String(date.getHours()).padStart(2, '0');
    const minute = String(date.getMinutes()).padStart(2, '0');
    
    if (year === now.getFullYear()) {
      return `${month}-${day} ${hour}:${minute}`;
    }
    return `${year}-${month}-${day} ${hour}:${minute}`;
  }

  async function fetchUnreadCount() {
    try {
      const res = await getUnreadCount();
      unreadCount.value = res.count || 0;
    } catch (e) {
      console.error('获取未读消息数失败:', e);
    }
  }

  async function fetchNotices() {
    try {
      const res = await getMyNoticeList();
      notices.value = res || [];
    } catch (e) {
      console.error('获取消息列表失败:', e);
      notices.value = [];
    }
  }

  async function handleNoticeClick(record: NoticeListItem) {
    try {
      const noticeId = parseInt(record.id, 10);
      if (!record.read) {
        await markNoticeRead(noticeId);
        record.read = true;
        record.titleDelete = true;
        
        const notice = notices.value.find((n) => n.id === noticeId);
        if (notice) {
          notice.is_read = true;
        }
        
        unreadCount.value = Math.max(0, unreadCount.value - 1);
        createMessage.success('已标记为已读');
      }
    } catch (e) {
      console.error('标记已读失败:', e);
    }
  }

  async function handleMarkAllRead() {
    try {
      await markAllNoticeRead();
      unreadCount.value = 0;
      notices.value.forEach((n) => {
        n.is_read = true;
      });
      createMessage.success('已全部标记为已读');
    } catch (e) {
      console.error('全部标记已读失败:', e);
    }
  }

  function handleVisibleChange(open: boolean) {
    if (open) {
      fetchNotices();
    }
  }

  watch(
    () => userStore.getUserInfo,
    () => {
      fetchUnreadCount();
    },
    { immediate: true }
  );

  onMounted(() => {
    fetchUnreadCount();
  });
</script>
<style lang="less">
  @prefix-cls: ~'@{namespace}-header-notify';

  .@{prefix-cls} {
    padding-bottom: 1px;

    &__overlay {
      max-width: 360px;
    }

    &__header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 8px 16px;
      border-bottom: 1px solid #f0f0f0;
      font-weight: 500;
    }

    &__empty {
      padding: 32px;
      text-align: center;
      color: #999;
    }

    .ant-tabs-content {
      width: 300px;
      max-height: 400px;
      overflow-y: auto;
    }

    .ant-badge {
      display: flex;
      align-items: center;
      font-size: 18px;

      .ant-badge-multiple-words {
        padding: 0 4px;
      }

      svg {
        width: 0.9em;
      }
    }
  }
</style>
