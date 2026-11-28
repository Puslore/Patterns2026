from Src.Logics.settings_manager import settings_manager
from Src.Logics.storage_manager import storage_manager
from Src.Logics.report_factory import report_factory
import connexion
from Src.Logics.settings_manager import settings_manager
from Src.Logics.convertor import convertor
from flask import request
from Src.Logics.crud_service import crud_service

# Необходимо установить pip install flask connexion
# source venv/bin/activate
# pip install "connexion[flask]"
# pip install "connexion[uvicorn]"
# pip install connexion[swagger-ui]
# swagger - http://0.0.0.0:8080/ui/

api = connexion.FlaskApp(__name__, specification_dir="./")

# Настройки
settings_manager = settings_manager()
settings_manager.load()

# Хранилище
storage_manager = storage_manager(settings_manager.settings)
storage_manager.build()

# Конвертор
worker = convertor()

# CRUD операции
service = crud_service(storage_manager)


"""
Получить отчет в формате по умолчанию
"""
@api.route("/api/get_default_report", methods=["GET"])
def get_default_report():
    try:
        key = request.args.get('type') 
        unique_code = request.args.get('unique_code')

        items = storage_manager.data[ key ]
        item = next((obj for obj in items if hasattr(obj, 'unique_code') and obj.unique_code == unique_code), None)

        factory = report_factory(settings_manager.settings)
        report_type = factory.create_default()
        result = report_type().build( item )
        
        return result.text, 200, {'Content-Type': result.format}
    except Exception as ex:
        return  f"Ошибка: {ex}!", 500

"""
Получить список типов сущностей
"""
@api.route("/api/get_type_entities", methods=["GET"])
def get_type_entities():
    source = storage_manager.domains()
    result = worker.serialize( source )
    return result, 200, {'Content-Type': 'text/json'}

"""
Получить список сущностей
"""
@api.route("/api/get_entities", methods=["GET"])
def get_entities():
    key = request.args.get('type')
    source = service.list( key )
    result = worker.serialize( source )
    return result, 200, {'Content-Type': 'text/json'}

    

if __name__ == "__main__":
    api.add_api('openapi.yaml')
    api.run(host = "0.0.0.0", port = 8080)
