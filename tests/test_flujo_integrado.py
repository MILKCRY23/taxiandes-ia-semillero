from src.orchestrator.graph_orquestador import TaxiAndesOrquestador

def main():
    orq = TaxiAndesOrquestador()
    respuesta = orq.responder("Hola, que hace el asistente de TaxiAndes en Quito?")
    print("RESPUESTA:\n", respuesta)

if __name__ == "__main__":
    main()
