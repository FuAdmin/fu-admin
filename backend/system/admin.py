from django.contrib import admin
from system.models import Notice

@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ['title', 'notice_type', 'is_read', 'user', 'create_datetime']
    list_filter = ['notice_type', 'is_read', 'create_datetime']
    search_fields = ['title', 'content']
    ordering = ['-create_datetime']
    readonly_fields = ['create_datetime', 'update_datetime']

    fieldsets = (
        (None, {
            'fields': ('title', 'content', 'notice_type', 'is_read', 'user')
        }),
        ('额外信息', {
            'fields': ('extra', 'color', 'remark'),
            'classes': ('collapse',)
        }),
        ('时间信息', {
            'fields': ('create_datetime', 'update_datetime'),
            'classes': ('collapse',)
        }),
    )
