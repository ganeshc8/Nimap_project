from rest_framework import viewsets, generics, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User

from .models import Client, Project
from .serializers import ClientSerializer, ProjectSerializer, ProjectBriefSerializer, UserMiniSerializer


class IsAuthenticatedOnly(permissions.IsAuthenticated):
    pass


class ClientViewSet(viewsets.ModelViewSet):
    """
    Endpoints:
      GET    /api/clients/           -> list
      POST   /api/clients/           -> create (sets created_by=request.user)
      GET    /api/clients/{id}/      -> detail (includes projects)
      PUT    /api/clients/{id}/      -> update
      PATCH  /api/clients/{id}/      -> partial update
      DELETE /api/clients/{id}/      -> delete (204)
      POST   /api/clients/{id}/projects/ -> create project under this client & assign users
    """
    queryset = Client.objects.all().order_by("id")
    serializer_class = ClientSerializer
    permission_classes = [IsAuthenticatedOnly]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def perform_update(self, serializer):
        # keep last editor as created_by per example (or remove this if you prefer to preserve original creator)
        serializer.save(created_by=self.request.user)

    def retrieve(self, request, *args, **kwargs):
        """
        Customize detail to include this client's projects list (id, name)
        as shown in email sample.
        """
        instance = self.get_object()
        data = ClientSerializer(instance).data
        data["projects"] = ProjectBriefSerializer(instance.projects.all(), many=True).data
        return Response(data)

    @action(detail=True, methods=["post"], url_path="projects")
    def create_project_for_client(self, request, pk=None):
        """
        POST /api/clients/{id}/projects/
        Body example:
        {
          "project_name": "Project A",
          "description": "optional",
          "user_ids": [1, 2]
        }
        """
        client = get_object_or_404(Client, pk=pk)
        payload = request.data.copy()

        # Accept 'project_name' in the body (per the mail), map to model 'name'
        if "project_name" in payload and "name" not in payload:
            payload["name"] = payload["project_name"]

        serializer = ProjectSerializer(data=payload, context={"request": request})
        serializer.is_valid(raise_exception=True)
        project = Project(
            client=client,
            name=serializer.validated_data.get("name"),
            description=serializer.validated_data.get("description", ""),
            created_by=request.user,
        )
        project.save()

        # Assign users if provided
        users = serializer.validated_data.get("users")
        if users:
            project.users.set(users)

        out = ProjectSerializer(project).data
        return Response(out, status=status.HTTP_201_CREATED)


class UserProjectsView(generics.ListAPIView):
    """
    GET /api/projects/  -> all projects assigned to the logged-in user
    Response fields include: id, project_name, created_at, created_by
    """
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticatedOnly]

    def get_queryset(self):
        return Project.objects.filter(users=self.request.user).order_by("id")
