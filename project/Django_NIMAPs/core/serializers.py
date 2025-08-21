from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Client, Project


class UserMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username"]


class ClientSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source="name")
    created_by = serializers.StringRelatedField()

    class Meta:
        model = Client
        fields = ["id", "client_name", "email", "company", "created_at", "created_by", "updated_at"]
        extra_kwargs = {
            "email": {"required": False, "allow_null": True, "allow_blank": True}
        }



# brief project for nesting inside client detail
class ProjectBriefSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ["id", "name"]


class ProjectSerializer(serializers.ModelSerializer):
    # Output
    project_name = serializers.CharField(source="name", read_only=True)
    client = serializers.StringRelatedField(read_only=True)            # shows client name
    users = UserMiniSerializer(many=True, read_only=True)
    created_by = serializers.StringRelatedField(read_only=True)

    # Input (write)
    client_id = serializers.PrimaryKeyRelatedField(
        queryset=Client.objects.all(), source="client", write_only=True, required=False
    )
    user_ids = serializers.PrimaryKeyRelatedField(
        many=True, queryset=User.objects.all(), source="users", write_only=True, required=False
    )
    name = serializers.CharField(write_only=True, required=False)  # allow raw 'name' if needed

    class Meta:
        model = Project
        fields = [
            "id",
            "project_name", "name",                    # 'project_name' for output, 'name' accepted on input
            "description",
            "client", "client_id",
            "users", "user_ids",
            "created_at", "created_by", "updated_at",
        ]
