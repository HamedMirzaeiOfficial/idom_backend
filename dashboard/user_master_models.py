from django.db import models
from django.contrib.auth import get_user_model
from organization.models import Company

User = get_user_model()


class RoleMaster(models.Model):
    """نقش‌های سیستم (Role Master) - برای Role (ERP) و Role (Add-In App)"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='role_masters',
                               verbose_name='شرکت')
    name = models.CharField(max_length=200, verbose_name='Role Name',
                           help_text='نام نقش (مثال: Admin)')
    role_type = models.CharField(max_length=50, verbose_name='نوع نقش',
                                help_text='ERP یا Add-In App')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "نقش"
        verbose_name_plural = "نقش‌ها"
        unique_together = ['company', 'name', 'role_type']
        ordering = ['name']
        indexes = [
            models.Index(fields=['company', 'is_active']),
            models.Index(fields=['role_type']),
        ]

    def __str__(self):
        return f"{self.name} ({self.role_type}) - {self.company.name}"


class UserMaster(models.Model):
    """کاربران سیستم (User Master)"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='user_masters',
                               verbose_name='شرکت')
    code = models.CharField(max_length=50, unique=True, verbose_name='Code',
                           help_text='کد یکتا کاربر')
    login_id = models.CharField(max_length=200, unique=True, verbose_name='Username/Login ID',
                               help_text='شناسه ورود کاربر')
    full_name = models.CharField(max_length=200, verbose_name='Full Name',
                                help_text='نام کامل')
    arabic_name = models.CharField(max_length=200, null=True, blank=True, verbose_name='Arabic Name',
                                  help_text='نام عربی')
    short_name = models.CharField(max_length=100, null=True, blank=True, verbose_name='Short Name',
                                 help_text='نام کوتاه')
    email = models.EmailField(verbose_name='Email', help_text='ایمیل کاربر')
    designation = models.CharField(max_length=200, null=True, blank=True, verbose_name='Designation',
                                   help_text='سمت (مثال: Employee)')
    role_erp = models.ForeignKey(RoleMaster, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='users_erp', verbose_name='Role (ERP)',
                                 help_text='نقش در ERP')
    role_addin_app = models.ForeignKey(RoleMaster, on_delete=models.SET_NULL, null=True, blank=True,
                                      related_name='users_addin', verbose_name='Role (Add-In App)',
                                      help_text='نقش در Add-In App')
    employee = models.ForeignKey('dashboard.Employee', on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='user_masters', verbose_name='Employee',
                                help_text='کارمند مرتبط')
    photo = models.ImageField(upload_to='users/photos/', null=True, blank=True, verbose_name='Photo',
                             help_text='عکس کاربر')
    login_password = models.CharField(max_length=128, verbose_name='Login Password',
                                     help_text='رمز ورود')
    document_password = models.CharField(max_length=128, null=True, blank=True,
                                        verbose_name='Password To Edit/Delete Documents',
                                        help_text='رمز برای ویرایش/حذف اسناد')
    must_change_password_next_login = models.BooleanField(default=False,
                                                          verbose_name='User must change password at next login')
    cannot_change_password = models.BooleanField(default=False,
                                                 verbose_name='User cannot change password at all (managed by someone else)')
    password_expires = models.BooleanField(default=False,
                                          verbose_name='Password expires as per company security policy (eg, every month)')
    enforce_strong_passwords = models.BooleanField(default=False,
                                                   verbose_name='Enforce strong passwords as per company security policy')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    is_stop_inactive = models.BooleanField(default=False, verbose_name='User Is On STOP / INACTIVE')
    posted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='created_user_masters', verbose_name='Posted By',
                                 help_text='کاربر ایجادکننده')
    user_created_date = models.DateField(null=True, blank=True, verbose_name='User-Created',
                                        help_text='تاریخ ایجاد کاربر')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "کاربر سیستم"
        verbose_name_plural = "کاربران سیستم"
        ordering = ['code', 'full_name']
        indexes = [
            models.Index(fields=['company', 'is_active']),
            models.Index(fields=['login_id']),
            models.Index(fields=['code']),
            models.Index(fields=['role_erp', 'role_addin_app']),
            models.Index(fields=['employee']),
        ]

    def __str__(self):
        return f"{self.full_name} ({self.login_id}) - {self.company.name}"


class UserPermission(models.Model):
    """دسترسی‌های کاربر (Add, Edit, Delete, Print, Approve, Results, etc.)"""
    user = models.ForeignKey(UserMaster, on_delete=models.CASCADE, related_name='permissions',
                            verbose_name='کاربر')
    can_add = models.BooleanField(default=False, verbose_name='Add')
    can_edit = models.BooleanField(default=False, verbose_name='Edit')
    can_delete = models.BooleanField(default=False, verbose_name='Delete')
    can_print = models.BooleanField(default=False, verbose_name='Print')
    can_approve = models.BooleanField(default=False, verbose_name='Approve')
    can_view_results = models.BooleanField(default=False, verbose_name='Results')
    cb4 = models.CharField(max_length=50, null=True, blank=True, verbose_name='CB4', default='-')
    llba = models.CharField(max_length=50, null=True, blank=True, verbose_name='LLBA', default='-')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "دسترسی کاربر"
        verbose_name_plural = "دسترسی‌های کاربران"
        unique_together = ['user']

    def __str__(self):
        return f"Permissions - {self.user.full_name}"


class UserConfiguration(models.Model):
    """تنظیمات کاربر (Toolbar Setup, Privileges & Restrictions, Print/Output, Defaults)"""
    class DocumentScrollingChoice(models.TextChoices):
        ALL_DOCUMENTS = 'all', 'All Documents'
        NONE = 'none', 'None'
        USERS_CREATED_ONLY = 'users_created', 'Users Created Only'
        ROLES_CREATED_ONLY = 'roles_created', 'Roles Created Only'

    class WindowLayoutChoice(models.TextChoices):
        TABBED_DOCUMENT = 'tabbed', 'Tabbed Document'
        MDI_ENVIRONMENT = 'mdi', 'MDI Environment'

    user = models.OneToOneField(UserMaster, on_delete=models.CASCADE, related_name='configuration',
                               verbose_name='کاربر')

    # Toolbar Setup
    toolbar_document_refresh_list = models.BooleanField(default=True, verbose_name='Document Refresh List')
    toolbar_add = models.BooleanField(default=False, verbose_name='Add')
    toolbar_new = models.BooleanField(default=False, verbose_name='New')
    toolbar_delete = models.BooleanField(default=False, verbose_name='Delete')
    toolbar_document_print = models.BooleanField(default=False, verbose_name='Document Print')
    toolbar_results = models.BooleanField(default=False, verbose_name='Results')
    toolbar_attachments = models.BooleanField(default=False, verbose_name='Attachments')
    toolbar_layouts = models.BooleanField(default=False, verbose_name='Layouts')
    toolbar_exports = models.BooleanField(default=False, verbose_name='Exports')

    # Result Options
    result_accounts_entry = models.BooleanField(default=True, verbose_name='Accounts Entry')
    result_related_documents = models.BooleanField(default=False, verbose_name='Related Documents')
    result_documents_properties = models.BooleanField(default=False, verbose_name='Documents Properties')
    result_document_forwarding = models.BooleanField(default=True, verbose_name='Document Forwarding')
    result_subsequent_document_allocation = models.BooleanField(default=False,
                                                               verbose_name='Subsequent Document Allocation')

    # Document Scrolling
    document_scrolling_mode = models.CharField(max_length=20, choices=DocumentScrollingChoice.choices,
                                              default=DocumentScrollingChoice.ALL_DOCUMENTS,
                                              verbose_name='Document Scrolling')
    scrolling_users = models.ManyToManyField(UserMaster, blank=True, related_name='scrolling_configs',
                                            verbose_name='Users (for Users Created Only)')
    scrolling_roles = models.ManyToManyField(RoleMaster, blank=True, related_name='scrolling_configs',
                                            verbose_name='Roles (for Roles Created Only)')

    # Privileges & Restrictions
    allow_drill_down_from_enquiry_forms = models.BooleanField(default=False,
                                                             verbose_name='Allow Drill Down From Enquiry Forms')
    modify_auto_document_number = models.BooleanField(default=False,
                                                     verbose_name='Modify Auto Document Number')
    allow_business_rules_violation = models.BooleanField(default=False,
                                                        verbose_name='Allow Business Rules Violation')
    allow_changing_mandatory_fields_while_editing = models.BooleanField(default=False,
                                                                       verbose_name='Allow Changing Of Mandatory Fields While Editing')
    allow_approval_cancellation = models.BooleanField(default=False,
                                                     verbose_name='Allow Approval Cancellation (Moved To Document Level)')
    allow_single_login_session_only = models.BooleanField(default=False,
                                                          verbose_name='Allow Single Login Session Only')
    track_user_actions_obsolete = models.BooleanField(default=False,
                                                      verbose_name='Track User Actions (Obsolete)')
    edit_delete_own_documents_only = models.BooleanField(default=False,
                                                        verbose_name='Edit/Delete Own Documents Only')
    user_with_special_privileges = models.BooleanField(default=False,
                                                      verbose_name='User With Special Privileges')
    block_copy_paste_from_grid_control = models.BooleanField(default=False,
                                                            verbose_name='Block Copy Paste From Grid Control')
    user_with_safe_mode_privileges = models.BooleanField(default=False,
                                                        verbose_name='User With SAFE MODE Privileges (FACTS User Only)')

    # Inventory Module Privileges
    user_can_view_cost = models.BooleanField(default=True, verbose_name='User Can View Cost')

    # HR & Payroll Module Privileges
    user_can_view_salaries = models.BooleanField(default=True, verbose_name='User Can View Salaries')

    # Dashboard Options
    show_kpi_tab = models.BooleanField(default=True, verbose_name='Show KPI Tab')
    show_bi_tab = models.BooleanField(default=False, verbose_name='Show Bi Tab')
    show_global_search_tab = models.BooleanField(default=False, verbose_name='Show Global Search Tab')
    show_workflow_approvals = models.BooleanField(default=False, verbose_name='Show Workflow Approvals')
    show_todays_follow_ups = models.BooleanField(default=False, verbose_name="Show Today's Follow Ups")
    show_user_chat = models.BooleanField(default=False, verbose_name='Show User Chat')
    show_collection_follow_ups = models.BooleanField(default=False, verbose_name='Show Collection Follow Ups')

    # Date Restrictions
    restrict_future_dated_transaction_days = models.IntegerField(default=0,
                                                                verbose_name='Restrict Future Dated Transaction For X Days')
    restrict_past_dated_transaction_days = models.IntegerField(default=0,
                                                               verbose_name='Restrict Past Dated Transaction For X Days')

    # Advanced Options
    prompt_before_closing_window = models.BooleanField(default=True, verbose_name='Prompt Before Closing Window')
    enable_one_step_ahead_option_in_list_view = models.BooleanField(default=False,
                                                                   verbose_name='Enable "One Step Ahead" Option In List View')
    assign_to_followup = models.BooleanField(default=False, verbose_name='Assign To FollowUp')

    # Print/Output Status
    print_preview = models.BooleanField(default=True, verbose_name='Preview')
    print_print = models.BooleanField(default=False, verbose_name='Print')
    print_zoom = models.BooleanField(default=False, verbose_name='Zoom')
    print_graph = models.BooleanField(default=False, verbose_name='Graph')
    print_schedule_as_email = models.BooleanField(default=False, verbose_name='Schedule As Email')
    print_gantt_chart_view = models.BooleanField(default=False, verbose_name='Gantt Chart View')
    print_pivots = models.BooleanField(default=False, verbose_name='Pivots')
    print_gauges = models.BooleanField(default=False, verbose_name='Gauges')
    print_screen = models.BooleanField(default=False, verbose_name='Screen')
    print_icon = models.BooleanField(default=False, verbose_name='Icon')
    print_calendar = models.BooleanField(default=False, verbose_name='Calendar')
    print_tree = models.BooleanField(default=False, verbose_name='Tree')

    # Export To
    export_excel = models.BooleanField(default=True, verbose_name='Excel')
    export_word = models.BooleanField(default=False, verbose_name='Word')
    export_pdf = models.BooleanField(default=False, verbose_name='PDF')
    export_html = models.BooleanField(default=False, verbose_name='HTML')
    export_text_file = models.BooleanField(default=False, verbose_name='Text File')

    # Attach Email As
    attach_email_excel = models.BooleanField(default=True, verbose_name='Excel')
    attach_email_word = models.BooleanField(default=False, verbose_name='Word')
    attach_email_pdf = models.BooleanField(default=False, verbose_name='PDF')
    attach_email_html = models.BooleanField(default=False, verbose_name='HTML')
    attach_email_text_file = models.BooleanField(default=False, verbose_name='Text File')

    # Publish To FTP As
    publish_ftp_pdf = models.BooleanField(default=False, verbose_name='PDF')
    publish_ftp_jpg = models.BooleanField(default=False, verbose_name='JPG')

    # Default Print/Output Status
    default_print_output_status = models.CharField(max_length=50, default='preview',
                                                  verbose_name='Default Print/Output Status',
                                                  help_text='مثال: Preview')

    # User Defaults
    permitted_divisions = models.JSONField(default=list, null=True, blank=True,
                                         verbose_name='Permitted Divisions',
                                         help_text='(None For All)')
    default_divisions = models.JSONField(default=list, null=True, blank=True,
                                       verbose_name='Default Divisions')
    default_divisions_fixed = models.BooleanField(default=True, verbose_name='Fixed (Default Divisions)')
    permitted_locations = models.JSONField(default=list, null=True, blank=True,
                                          verbose_name='Permitted Locations',
                                          help_text='(None For All)')
    default_location = models.JSONField(default=list, null=True, blank=True,
                                       verbose_name='Default Location')
    default_location_fixed = models.BooleanField(default=True, verbose_name='Fixed (Default Location)')
    salesman = models.CharField(max_length=200, null=True, blank=True, verbose_name='Salesman')
    employee_code = models.CharField(max_length=100, null=True, blank=True, verbose_name='Employee Code')
    employee_code_fixed = models.BooleanField(default=True, verbose_name='Fixed (Employee Code)')
    rows_in_list = models.IntegerField(default=1000000, verbose_name='Rows In List',
                                      help_text='مثال: 1,000,000')
    ui_culture = models.CharField(max_length=50, default='English', verbose_name='UI Culture',
                                 help_text='مثال: English')
    theme = models.CharField(max_length=50, default='Silver', verbose_name='Theme',
                            help_text='مثال: Silver')

    # Footer Tool Bar Buttons
    show_customer_layer_help_for_the_form = models.BooleanField(default=True,
                                                               verbose_name='Show Customer Layer Help For The Form')
    show_factory_layer_help_for_the_form = models.BooleanField(default=False,
                                                             verbose_name='Show Factory Layer Help For The Form')
    show_simple_note_about_functional_purpose_of_this_form = models.BooleanField(default=False,
                                                                                verbose_name='Show Simple Note About Functional Purpose Of This Form')
    show_context_help_for_each_field = models.BooleanField(default=False,
                                                          verbose_name='Show Context Help For Each Field')
    allow_to_context_help_for_each_field_in_this_form = models.BooleanField(default=False,
                                                                            verbose_name='Allow To Context Help For Each Field In This Form')
    customize_forms = models.BooleanField(default=False,
                                         verbose_name='Customize Forms (Design Control For Software Engineers)')

    # Footer Tool Bar Options For Master List Only
    show_excel_export_button = models.BooleanField(default=True, verbose_name='Show Excel Export Button')
    show_grid_print_screen_button = models.BooleanField(default=False,
                                                       verbose_name='Show Grid Print (Screen) Button')
    show_cell_value_in_another_text_box = models.BooleanField(default=False,
                                                             verbose_name='Show Cell Value In Another Text Box')

    # Share Buttons
    share_plain_text_email = models.BooleanField(default=False, verbose_name='Plain Text Email')
    share_sms = models.BooleanField(default=False, verbose_name='SMS')

    # Window Layout
    window_layout = models.CharField(max_length=20, choices=WindowLayoutChoice.choices,
                                    default=WindowLayoutChoice.TABBED_DOCUMENT, verbose_name='Window Layout')

    # Options
    set_enter_key_as_navigation_key = models.BooleanField(default=True,
                                                         verbose_name='Set ENTER Key As Navigation Key (Instead Of TAB Key)')

    # Social Media (Under R&D)
    social_whatsapp = models.BooleanField(default=False, verbose_name='WhatsApp')
    social_facebook = models.BooleanField(default=False, verbose_name='Facebook')

    # Reminders, Constants, User Defined (stored as JSON for flexibility)
    reminders_config = models.JSONField(default=dict, null=True, blank=True, verbose_name='Reminders Configuration')
    constants_config = models.JSONField(default=dict, null=True, blank=True, verbose_name='Constants Configuration')
    user_defined_config = models.JSONField(default=dict, null=True, blank=True, verbose_name='User Defined Configuration')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "تنظیمات کاربر"
        verbose_name_plural = "تنظیمات کاربران"

    def __str__(self):
        return f"Configuration - {self.user.full_name}"


class Reminder(models.Model):
    """یادآوری‌ها برای User Configuration - Reminders Section"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='reminders',
                               verbose_name='شرکت')
    user = models.ForeignKey(UserMaster, on_delete=models.CASCADE, null=True, blank=True,
                           related_name='reminders', verbose_name='کاربر',
                           help_text='اگر خالی باشد، یادآوری عمومی است')
    code = models.CharField(max_length=50, verbose_name='Code',
                           help_text='کد یکتا یادآوری')
    description = models.TextField(verbose_name='Description',
                                  help_text='توضیحات یادآوری')
    group_name = models.CharField(max_length=200, null=True, blank=True, verbose_name='Group Name',
                                 help_text='نام گروه')
    order = models.IntegerField(default=0, verbose_name='Order',
                               help_text='ترتیب نمایش')
    right_panel = models.BooleanField(default=False, verbose_name='Right Panel',
                                     help_text='نمایش در پنل راست')
    grouping_field = models.CharField(max_length=200, null=True, blank=True, verbose_name='Grouping Field',
                                     help_text='فیلد گروه‌بندی')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "یادآوری"
        verbose_name_plural = "یادآوری‌ها"
        unique_together = ['company', 'code']
        ordering = ['order', 'code']
        indexes = [
            models.Index(fields=['company', 'user', 'is_active']),
            models.Index(fields=['group_name', 'order']),
        ]

    def __str__(self):
        return f"{self.code} - {self.description[:50]}"


class Constant(models.Model):
    """ثابت‌ها برای User Configuration - Constants Section"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='constants',
                               verbose_name='شرکت')
    user = models.ForeignKey(UserMaster, on_delete=models.CASCADE, null=True, blank=True,
                            related_name='constants', verbose_name='کاربر',
                            help_text='اگر خالی باشد، ثابت عمومی است')
    name = models.CharField(max_length=200, verbose_name='Name',
                           help_text='نام ثابت')
    value = models.TextField(verbose_name='Value',
                            help_text='مقدار ثابت')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "ثابت"
        verbose_name_plural = "ثابت‌ها"
        unique_together = ['company', 'user', 'name']
        ordering = ['name']
        indexes = [
            models.Index(fields=['company', 'user', 'is_active']),
            models.Index(fields=['name']),
        ]

    def __str__(self):
        return f"{self.name} = {self.value[:50]}"


class UserDefinedField(models.Model):
    """فیلدهای تعریف شده توسط کاربر - User Defined Section"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='user_defined_fields',
                               verbose_name='شرکت')
    user = models.ForeignKey(UserMaster, on_delete=models.CASCADE, related_name='user_defined_fields',
                            verbose_name='کاربر')
    label_number = models.IntegerField(verbose_name='Label Number',
                                      help_text='شماره برچسب (1-10)')
    label_text = models.CharField(max_length=200, null=True, blank=True, verbose_name='Label Text',
                                 help_text='متن برچسب (مثال: UD Label 1)')
    value = models.TextField(null=True, blank=True, verbose_name='Value',
                            help_text='مقدار فیلد')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "فیلد تعریف شده توسط کاربر"
        verbose_name_plural = "فیلدهای تعریف شده توسط کاربر"
        unique_together = ['company', 'user', 'label_number']
        ordering = ['label_number']
        indexes = [
            models.Index(fields=['company', 'user', 'label_number']),
        ]

    def __str__(self):
        return f"{self.label_text or f'UD Label {self.label_number}'} - {self.user.full_name}"


class Module(models.Model):
    """ماژول‌های سیستم - Menu Master"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='modules',
                               verbose_name='شرکت')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True,
                              related_name='children', verbose_name='ماژول والد',
                              help_text='برای ماژول‌های زیرمجموعه')
    name = models.CharField(max_length=200, verbose_name='Module Name',
                           help_text='نام ماژول (مثال: Events, Employees, Cameras)')
    slug = models.SlugField(max_length=200, verbose_name='Slug')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    icon = models.CharField(max_length=50, null=True, blank=True, verbose_name='آیکون',
                           help_text='آیکون ماژول')
    order = models.IntegerField(default=0, verbose_name='ترتیب')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "ماژول"
        verbose_name_plural = "ماژول‌ها"
        unique_together = ['company', 'slug']
        ordering = ['order', 'name']
        indexes = [
            models.Index(fields=['company', 'parent', 'is_active']),
            models.Index(fields=['order']),
        ]

    def __str__(self):
        if self.parent:
            return f"{self.parent.name} > {self.name}"
        return self.name


class RoleModule(models.Model):
    """ارتباط نقش‌ها با ماژول‌ها - Selected Modules برای Role Master"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='role_modules',
                               verbose_name='شرکت')
    role = models.ForeignKey(RoleMaster, on_delete=models.CASCADE, related_name='role_modules',
                            verbose_name='نقش')
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='role_modules',
                              verbose_name='ماژول')
    order = models.IntegerField(default=0, verbose_name='ترتیب',
                               help_text='ترتیب نمایش در Selected Modules')
    is_default = models.BooleanField(default=False, verbose_name='پیش‌فرض',
                                    help_text='برای Set Default Modules')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "ماژول نقش"
        verbose_name_plural = "ماژول‌های نقش"
        unique_together = ['role', 'module']
        ordering = ['order', 'module__name']
        indexes = [
            models.Index(fields=['company', 'role', 'order']),
            models.Index(fields=['module', 'is_default']),
        ]

    def __str__(self):
        return f"{self.role.name} - {self.module.name}"

