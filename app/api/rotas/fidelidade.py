from fastapi import APIRouter, Depends

from app.api.deps import get_current_user, get_db
from app.api.schemas import ERROS, ExtratoItemOut, FidelidadeOut, SimulacaoIn, SimulacaoOut
from app.api.serializacao import serializar_extrato
from app.application import servico_fidelidade as fidelidade

router = APIRouter(prefix="/fidelidade", tags=["Fidelidade"])


@router.get("/{cliente_id}", response_model=FidelidadeOut, responses=ERROS, summary="Saldo de pontos do cliente")
def saldo(cliente_id: int, db=Depends(get_db), usuario=Depends(get_current_user)):
    return fidelidade.consultar_saldo(db, usuario, cliente_id)


@router.get("/{cliente_id}/extrato", response_model=list[ExtratoItemOut], responses=ERROS, summary="Histórico de pontos")
def extrato(cliente_id: int, db=Depends(get_db), usuario=Depends(get_current_user)):
    return [serializar_extrato(item) for item in fidelidade.listar_extrato(db, usuario, cliente_id)]


@router.post("/simular", response_model=SimulacaoOut, responses=ERROS, summary="Simular resgate sem gravar o pedido")
def simular(dados: SimulacaoIn, db=Depends(get_db), usuario=Depends(get_current_user)):
    return fidelidade.simular_resgate(db, usuario, dados.pontos, dados.subtotal, dados.clienteId)
