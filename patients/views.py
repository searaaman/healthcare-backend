from django.shortcuts import get_object_or_404
from rest_framework import generics, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Patient, PatientDoctor
from .serializers import MappingSerializer, PatientSerializer


class PatientViewSet(viewsets.ModelViewSet):
    serializer_class = PatientSerializer

    def get_queryset(self):
        return Patient.objects.filter(created_by=self.request.user)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


def user_mappings(user):
    return PatientDoctor.objects.filter(patient__created_by=user).select_related("patient", "doctor")


class MappingListCreateView(generics.ListCreateAPIView):
    serializer_class = MappingSerializer

    def get_queryset(self):
        return user_mappings(self.request.user)


class MappingDetailView(APIView):
    """The spec puts two meanings on /api/mappings/<id>/:
    GET treats it as a patient id (that patient's doctors), DELETE treats it as a mapping id."""

    def get(self, request, pk):
        patient = get_object_or_404(Patient, pk=pk, created_by=request.user)
        mappings = user_mappings(request.user).filter(patient=patient)
        return Response(MappingSerializer(mappings, many=True, context={"request": request}).data)

    def delete(self, request, pk):
        get_object_or_404(user_mappings(request.user), pk=pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
