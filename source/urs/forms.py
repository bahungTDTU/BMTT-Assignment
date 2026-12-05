from decimal import Decimal

from django import forms
from django.contrib.auth import password_validation
from django.contrib.auth.forms import PasswordChangeForm
from django.core.validators import MaxLengthValidator, RegexValidator

from .audit_indicators import INDICATORS
from .models import AcademicTerm, Enrollment, EnrollmentStatus, Event, Membership, Result, Role, Student, User, WithdrawalReason


class AllowedFields:
    def clean(self):
        cleaned = super().clean()
        if set(self.data) - self.fields.keys() - {"csrfmiddlewaretoken"}:
            raise forms.ValidationError("The request contained an unexpected field.")
        return cleaned


class LoginForm(forms.Form):
    username = forms.CharField(max_length=150, widget=forms.TextInput(
        attrs={"autocomplete": "username", "autocapitalize": "none"}))
    password = forms.CharField(max_length=256, strip=False, widget=forms.PasswordInput(
        attrs={"autocomplete": "current-password"}))


class FactorCodeForm(AllowedFields, forms.Form):
    code = forms.CharField(label="Authenticator or recovery code", max_length=64,
                           widget=forms.TextInput(attrs={"autocomplete": "one-time-code", "spellcheck": "false"}))


class StepUpForm(FactorCodeForm):
    password = forms.CharField(max_length=256, strip=False, widget=forms.PasswordInput(
        attrs={"autocomplete": "current-password"}))
    field_order = ("password", "code")

    def __init__(self, *args, enrolled, **kwargs):
        super().__init__(*args, **kwargs)
        if not enrolled:
            self.fields.pop("code")


class ChangePasswordForm(AllowedFields, PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.validators.append(MaxLengthValidator(256))
            field.widget.attrs["maxlength"] = 256

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("new_password1") and cleaned.get("new_password1") == cleaned.get("old_password"):
            self.add_error("new_password1", "Choose a password different from your current password.")
        return cleaned


class RoleSelectForm(AllowedFields, forms.Form):
    role = forms.ChoiceField(label="Active role")

    def __init__(self, user_roles, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["role"].choices = [(value, Role(value).label) for value in user_roles]


class ContactForm(AllowedFields, forms.ModelForm):
    class Meta:
        model = Student
        fields = ["email", "phone", "address"]
        widgets = {"address": forms.Textarea(attrs={"rows": 3})}


class StudentForm(ContactForm):
    class Meta(ContactForm.Meta):
        fields = ["code", "full_name", "program", *ContactForm.Meta.fields]


class StudentCreateForm(StudentForm):
    user = forms.ModelChoiceField(queryset=User.objects.none(), label="Student account")

    class Meta(StudentForm.Meta):
        fields = ["user", *StudentForm.Meta.fields]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["user"].queryset = User.objects.filter(
            is_active=True, student__isnull=True,
            pk__in=Membership.objects.filter(role_id=Role.STUDENT).values("user_id"),
        ).only("id", "username").order_by("username")


class EnrollmentCreateForm(AllowedFields, forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ["student", "course"]

    def __init__(self, *args, students, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["student"].queryset = students


class EnrollmentStatusForm(AllowedFields, forms.Form):
    status = forms.ChoiceField(choices=EnrollmentStatus)
    reason = forms.ChoiceField(label="Withdrawal reason", choices=[("", "Not specified"), *WithdrawalReason.choices],
                               required=False)

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("reason") and cleaned.get("status") != EnrollmentStatus.WITHDRAWN:
            self.add_error("reason", "Select a reason only when withdrawing the enrollment.")
        return cleaned


class GradeForm(AllowedFields, forms.Form):
    score = forms.DecimalField(min_value=Decimal("0"), max_value=Decimal("10"),
                               max_digits=4, decimal_places=2,
                               help_text="Enter a value from 0.00 to 10.00.")


class GradeEditForm(GradeForm):
    revision = forms.IntegerField(min_value=1, max_value=2**31 - 1, widget=forms.HiddenInput)


class AccountForm(AllowedFields, forms.Form):
    username = forms.CharField(max_length=150, validators=[
        RegexValidator(r"^[a-zA-Z0-9_.-]+$", "Use letters, numbers, dots, hyphens or underscores."),
    ])
    password = forms.CharField(max_length=256, strip=False,
                               widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
                               help_text="Use at least 12 characters.")

    def clean_username(self):
        username = self.cleaned_data["username"].lower()
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("This username is already in use.")
        return username

    def clean(self):
        cleaned = super().clean()
        if "password" in cleaned and "username" in cleaned:
            try:
                password_validation.validate_password(cleaned["password"],
                                                      User(username=cleaned["username"]))
            except forms.ValidationError as exc:
                self.add_error("password", exc)
        return cleaned


class MembershipForm(AllowedFields, forms.Form):
    role = forms.ChoiceField(choices=Role)
    operation = forms.ChoiceField(choices=[("add", "Assign"), ("remove", "Remove")])


class ConfirmForm(AllowedFields, forms.Form):
    pass


class AuditFilter(forms.Form):
    event = forms.ChoiceField(choices=[("", "All events"), *Event.choices], required=False)
    result = forms.ChoiceField(choices=[("", "All results"), *Result.choices], required=False)
    actor = forms.IntegerField(label="Actor ID", required=False, min_value=1, max_value=2**63 - 1)
    from_date = forms.DateField(required=False, label="From date (UTC)",
                                widget=forms.DateInput(attrs={"type": "date"}))
    to_date = forms.DateField(required=False, label="Through date (UTC)",
                              widget=forms.DateInput(attrs={"type": "date"}))
    request_id = forms.UUIDField(label="Request ID", required=False)
    window = forms.ChoiceField(choices=[("", "Any time"), ("24h", "Last 24 hours")], required=False)
    signal = forms.ChoiceField(label="Activity", choices=[("", "All activity"), *(
        (key, indicator.label) for key, indicator in INDICATORS.items()
    )], required=False)
    date = forms.DateField(required=False, widget=forms.HiddenInput)

    def clean(self):
        values = super().clean()
        day = values.get("date")
        start, end = values.get("from_date"), values.get("to_date")
        if values.get("window") and (day or start or end):
            raise forms.ValidationError("Choose a recent window or enter dates.")
        if day and (start or end):
            raise forms.ValidationError("Use a date range or a single date.")
        if start and end and start > end:
            self.add_error("to_date", "Enter a date on or after the start date.")
        if day:
            values["from_date"] = values["to_date"] = day
        return values


class SearchForm(forms.Form):
    q = forms.CharField(label="Search", required=False, max_length=80,
                        widget=forms.TextInput(attrs={"type": "search"}))


class AcademicFilter(SearchForm):
    term = forms.ModelChoiceField(queryset=AcademicTerm.objects.none(), required=False, empty_label="All terms")

    def __init__(self, *args, terms, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["term"].queryset = terms


class EnrollmentSearchForm(SearchForm):
    status = forms.ChoiceField(choices=[("", "All statuses"), *EnrollmentStatus.choices], required=False)


class AccountDirectoryFilter(SearchForm):
    status = forms.ChoiceField(choices=[("", "Any status"), ("enabled", "Enabled"), ("disabled", "Disabled")],
                               required=False)
    role = forms.ChoiceField(choices=[("", "All roles"), *Role.choices], required=False)


class StudentEnrollmentFilter(AcademicFilter):
    status = forms.ChoiceField(choices=[("", "All statuses"), *EnrollmentStatus.choices], required=False)
    grade = forms.ChoiceField(label="Grade availability", required=False,
                             choices=[("", "Any grade"), ("recorded", "Recorded"), ("pending", "Not recorded")])
