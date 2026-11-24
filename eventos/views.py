from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from django.shortcuts import get_object_or_404

from .models import Evento, Atividade, Participante
from .serializers import EventoSerializer, AtividadeSerializer, ParticipanteSerializer


# ==========================================
# EVENTOS
# ==========================================

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticatedOrReadOnly])
def listar_criar_eventos(request):
    if request.method == 'GET':
        eventos = Evento.objects.all()
        serializer = EventoSerializer(eventos, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        serializer = EventoSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'DELETE'])
# O padrão é IsAuthenticated pelo settings.py, então não precisamos decorar aqui, 
# mas se quiser ser explícito, pode usar @permission_classes([IsAuthenticated])
def detalhar_evento(request, id):
    evento = get_object_or_404(Evento, id=id)
    if request.method == 'GET':
        serializer = EventoSerializer(evento)
        return Response(serializer.data, status=status.HTTP_200_OK)
    elif request.method == 'PUT':
        serializer = EventoSerializer(evento, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'DELETE':
        evento.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# ==========================================
# ATIVIDADES
# ==========================================

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticatedOrReadOnly])
def listar_criar_atividades(request):
    if request.method == 'GET':
        atividades = Atividade.objects.all()
        serializer = AtividadeSerializer(atividades, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    elif request.method == 'POST':
        serializer = AtividadeSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'DELETE'])
def detalhar_atividade(request, id):
    atividade = get_object_or_404(Atividade, id=id)
    if request.method == 'GET':
        serializer = AtividadeSerializer(atividade)
        return Response(serializer.data)
    elif request.method == 'PUT':
        serializer = AtividadeSerializer(atividade, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'DELETE':
        atividade.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# ==========================================
# PARTICIPANTES
# ==========================================

@api_view(['GET', 'POST'])
def listar_criar_participantes(request):
    if request.method == 'GET':
        participantes = Participante.objects.all()
        serializer = ParticipanteSerializer(participantes, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    elif request.method == 'POST':
        serializer = ParticipanteSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'DELETE'])
def detalhar_participante(request, id):
    participante = get_object_or_404(Participante, id=id)
    if request.method == 'GET':
        serializer = ParticipanteSerializer(participante)
        return Response(serializer.data)
    elif request.method == 'PUT':
        serializer = ParticipanteSerializer(participante, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'DELETE':
        participante.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# ==========================================
# RELACIONAMENTOS (FRENTE A)
# ==========================================

@api_view(['GET', 'POST'])
def evento_atividades(request, id):
    evento = get_object_or_404(Evento, id=id) 

    if request.method == 'GET':
        atividades = evento.atividades.all()
        serializer = AtividadeSerializer(atividades, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        data = request.data.copy()
        data['evento'] = evento.id
        serializer = AtividadeSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT'])
def atividade_responsavel(request, id):
    atividade = get_object_or_404(Atividade, id=id)

    if request.method == 'GET':
        if atividade.responsavel:
            serializer = ParticipanteSerializer(atividade.responsavel)
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response({"detail": "Nenhum responsável definido."}, status=status.HTTP_200_OK)

    elif request.method == 'PUT':
        participante_id = request.data.get('responsavel_id')
        if not participante_id:
            return Response({"detail": "Informe o responsavel_id."}, status=status.HTTP_400_BAD_REQUEST)
            
        participante = get_object_or_404(Participante, id=participante_id)
        atividade.responsavel = participante
        atividade.save()
        serializer = AtividadeSerializer(atividade)
        return Response(serializer.data, status=status.HTTP_200_OK)


# ==========================================
# RELACIONAMENTOS (FRENTE B) E DASHBOARD
# ==========================================

@api_view(['GET', 'POST'])
def evento_participantes(request, id):
    evento = get_object_or_404(Evento, id=id)

    if request.method == 'GET':
        participantes = evento.participantes.all()
        serializer = ParticipanteSerializer(participantes, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        participante_id = request.data.get('participante_id')
        if not participante_id:
            return Response({"detail": "Informe o participante_id."}, status=status.HTTP_400_BAD_REQUEST)
            
        participante = get_object_or_404(Participante, id=participante_id)
        
        if participante in evento.participantes.all():
            return Response({"detail": "Participante já inscrito neste evento."}, status=status.HTTP_400_BAD_REQUEST)
            
        evento.participantes.add(participante)
        return Response({"detail": "Inscrição realizada com sucesso."}, status=status.HTTP_201_CREATED)

@api_view(['GET'])
def evento_dashboard(request, id):
    evento = get_object_or_404(
        Evento.objects.prefetch_related('atividades__responsavel', 'participantes'), 
        id=id
    )
    
    dados_dashboard = {
        "evento": EventoSerializer(evento).data,
        "participantes": ParticipanteSerializer(evento.participantes.all(), many=True).data,
        "atividades": []
    }
    
    for atividade in evento.atividades.all():
        ativ_data = AtividadeSerializer(atividade).data
        ativ_data['responsavel'] = ParticipanteSerializer(atividade.responsavel).data if atividade.responsavel else None
        dados_dashboard["atividades"].append(ativ_data)

    return Response(dados_dashboard, status=status.HTTP_200_OK)