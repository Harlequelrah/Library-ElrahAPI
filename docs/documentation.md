# **`Documentation`**

Ce package contient plusieurs modules utiles pour accélérer et modulariser le dévéloppement avec FASTAPI. Voici un aperçu de leurs fonctionnalités.

# **1. `Commandes`**

## **1.1. `Commande de création du projet`**

Cette commande permet de générer un projet FASTAPI avec une archictecture définie

```bash
elrahapi startproject nomduprojet
```

**`architecture minimale`** (les répertoires `auth`, `logger`, `tests` et `database/seeders` sont optionnels) :

```
nomduprojet/
├── __init__.py
├── .gitignore
├── pytest.ini
├── alembic/
├── README.md
├── .env
├── .env.example
├── alembic.ini
├── requirements.txt
├── __main__.py
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── settings/
```

**`app/settings/` créé par défaut :**

```
app/settings/
├── __init__.py
├── config/
│   ├── __init__.py
│   ├── database_config.py
│   └── env_config.py
└── database/
    ├── __init__.py
    ├── base.py
    └── models_metadata.py
```

Les options ajoutent les éléments correspondants :

- `--auth` : configuration et fichiers d'authentification ;
- `--logger` : routeur et modèles de logs ;
- `--seeders` : seeders et configuration de journalisation ;
- `--tests` : dossier de tests.

Les fichiers générés par `--logger` et les seeders par défaut de `--seeders` importent la configuration d'authentification. Pour utiliser ces options avec les modèles fournis, inclure aussi `--auth`.

## **1.2. `Commande de mise à jour de l'application`**

```bash
   cd myproject
   elrahapi updateproject
```

**Note** : Ces options peuvent être passées à `startproject` ou `updateproject` :
`--tests`, `--logger`, `--auth` et `--seeders`.

## **1.3. `Commande de lancement de l'application`**

```bash
  elrahapi run
```

ou

```bash
  fastapi run app/main.py --reload --host=127.0.0.1
```

## **1.4. `Commande de génération d'une application`**

Cette commande permet de créer une application dans le projet

```bash
  elrahapi startapp sqlapp
```

**`architecture`:**

```
sqlapp/
├── __init__.py
├── cruds.py
├── models.py
├── router.py
├── schemas.py
├── utils.py
├── meta_models.py
```

## **1.5. `Commande pour avoir de l'aide`**

```bash
  elrahapi --help
```

Les commandes des seeders prennent l'action en argument positionnel (`up` ou `down`), et non sous la forme `--up`/`--down` :

```bash
elrahapi run_seed nomduseeder [up|down]
elrahapi run_seed_manager [up|down]
elrahapi generate_secret_key [HS256|HS384|HS512]
```

`generate_secret_key` écrit la clé et l'algorithme dans le fichier `.env` du dossier courant (algorithme par défaut : `HS256`).

# **2. `Modules`**

## **2.1. Module `exception`**

Ce module contient des exceptions personnalisées utilisés dans cette bibliothèque

### **2.1.1. Sous module `auth_exception`**

ce sous module dispose de quelques variables d'exceptions prédéfinies liés à l'authentification

- `INVALID_CREDENTIALS_CUSTOM_HTTP_EXCEPTION` : exception personnalisée de paramètres d'authentification invalides .

- `INACTIVE_USER_CUSTOM_HTTP_EXCEPTION` : exception personnalisée de compte utilisateur inactive .

- `INSUFICIENT_PERMISSIONS_CUSTOM_HTTP_EXCEPTION` : exception personnalisée lorsqu'un utilisateur n'a pas les permissions suffisantes pour acceder à une ressource .

### **2.1.2. Sous module `exceptions_utils`**

ce sous module contient des fonction utilitaires pour les exceptions

- `raise_custom_http_exception` : lève une erreur CustomHttpException
  - **paramètres** :
    - `status_code` : **int**

    - `detail` : **str**

### **2.1.3. Sous module `custom_http_exception`**

- `CustomHttpException` : génère une exception personnalisé qui definit une exception de type HTTPExeption.

## **2.2. Module `utility`**

Ce module contient des utilitaires comme des fonctions , des variables , des classes ou des types.

### **2.2.1. Sous module `utils`**

Ce sous module contient des quelques fonctions utiles .

- **`update_entity`**: mets à jour les champs d'une entité objet .
  - **paramètres** :
    - existing_entity : l'entité existante à mettre à jour.

    - update_entity : **Type[BaseModel]** l'entité pour mettre : l'entité pour la mise à jour .

  - **sortie** : **existing_entity** , l'entité mise à jour.

- **`validate_value`** : permet valider une valeur pour s'assurer qu'il est conforme à son type.
  - **paramètres** :
    - value : la valeur à vérifier.

  - **sortie** : **value**

  - **utilisation** :

  ```python
  myvalue= validate_value("True") # retourne True
  ```

- **`map_list_to_sqlalchemy_list`** : map une liste d'objet d'une classe pydantic en une liste d'objet d'une classe sqlalchemy .
  - **paramètres** :
    - obj_list : **list[BaseModel]** , la liste d'objet à mapper

    - obj_sqlalchemy_class : **type** , la classe sqlalchemy

    - obj_pydantic_class : **Type[BaseModel]** , la classe pydantic

  - **sortie** : **list[obj_sqlalchemy_class]**

- **`get_pks`** : retourne une liste des valeurs des clés primaires d'une liste d'instance d'une entité .
  - **paramètres** :
    - l : **list** , la liste d'instances

    - pk_name : **str** , le nom de la clé primaire

  - **sortie** : **list**

- **`get_filters`** : récupère les paramètres de requête dans un dictionnaire .
  - **paramètres** :
    - request: **Request**

  - **sortie** : **dict[str, Any]**

- **`apply_filters`** : renvoie une requête **Select** filtrée par les valeurs d'un dictionnaire _filters_.
  - **paramètres** :
    - stmt: **Select**

    - crud_models: **CrudModels**

    - filters: **dict[str, Any]**

  - **sortie** : **Select**

- **`exec_stmt`** : execute une requête **Select** en prennant en compte les sessions synchrones et asynchrones.
  - **paramètres** :
    - stmt: **Select**

    - session: **ElrahSession**

    - with_scalar: **bool** , pour la méthode scalar

    - with_scalars: **bool** , pour la méthode scalars

  - **sortie** : Le résultat

**Note** : Si with*scalar et with_scalars sont à False la méthode execute* sera utilisée .

- **`get_entities_all_privilege_data`** : renvoie une liste de nom de `PrivilegeCreateModel` pour une liste de noms d'entités.
  - **paramètres** :
    - entities_names: **list[str]**

  - **sortie** : **list[BaseModel]**

### **2.2.2. Sous module `patterns`**

Ce sous module comporte quelques regex utilisables comme pattern dans les schemas de validations pydantic

- `TELEPHONE_PATTERN` : pour les numéros de téléphone

- `URL_PATTERN` : pour les urls

### **2.2.3. Sous module `types`**

Ce sous module comporte certaines types réutilisables .

- **`ElrahSession`** : un alias pour représenter une session synchrone ou asynchrone

### **2.2.4. Sous module `schemas`**

Ce sous module comporte des schémas pydantic réutilisables .

- **`CountModel`** , un schéma de retour des statistiques de `DefaultRoutesName.COUNT` :
  - total_count: int

  - daily_total_count: int

  - seven_previous_day_total_count: int

  - monthly_total_count: int

- **`AdditionalSchemaFields`** , Un schéma utilitaire avec des champs additionels :
- date_created: **datetime**

- date_updated: **datetime**

- date_deleted: **datetime | None**

- is_deleted: **bool**

### **2.2.5. Sous module `models`**

    - date_created :  **mapped_column(DateTime)**

    - date_updated :  **mapped_column(DateTime)**

    - is_deleted :  **mapped_column(Boolean)**

    - date_deleted : **mapped_column(DateTime)**

## **2.3. Module `authentication`**

Ce module contient des classes et des fonctions utilisées pour l'authentification.

### **2.3.1. Sous module `token`**

Ce sous module définit des classes pydantics et enumerations pour la gestions des tokens :

- AccessToken :
  - access_token : **str**

  - token_type : **str**

- RefreshToken :
  - refresh_token : **str**

  - token_type : **str**

- Token :
  - access_token : **str**

  - refresh_token : **str**

  - token_type : **str**

- TempToken :
  - temp_token: str
  - token_type: str

- FullTempToken :
  - full_temp_token: str
  - status: str
  - message: str
  - token_type: str

- TokenType(Enum):
  - ACCESS_TOKEN
  - REFRESH_TOKEN
  - TEMP_TOKEN
  - FULL_TEMP_TOKEN
  - TOKEN

### **2.3.2 Sous module `authentication_namespace`**

Ce sous module comporte des variables , constantes et éléments réutilisable dans l'authentifiation

- `TOKEN_URL` : L'url d'authentification

- `OAUTH2_SCHEME` : Le schéma d'authentification définit sur `TOKEN_URL`

- `REFRESH_TOKEN_EXPIRATION`

- `ACCESS_TOKEN_EXPIRATION`

- `TEMP_TOKEN_EXPIRATION`

- `OTP_EXPIRE_TIME`

Les durées de validité sont exprimées en millisecondes.

### **2.3.3 Sous module `authentication_manager`**

ce sous module définit les classes et fonctions utilisées pour l'authentification

**`Classe AuthenticationManager`**: classe principale pour gérer l'authentification

**Attributs**

- `authentication_models` : **CrudModels** , definit les classes et attributs pour l'authentification

- `access_token_expiration`

- `refresh_token_expiration`

- `temp_token_expiration`

- `session_manager` : **SessionManager** , le gestionnaire de session

- `auth_handler` : **AuthHandler**

- `__init__` :
  - **paramètres** :
    - `authentication_models` : **CrudModels** , definit les classes et attributs pour l'authentification
    - `session_manager` : **SessionManager**
    - `auth_handler` : **AuthHandler**, configuré avec les paramètres de sécurité et d'environnement

- `authenticate_user` : authentifie un utilisateur
  - **paramètres** :
    - password : **str**
    - session : **ElrahSession**
    - sub : **str | None** (username, email ou identifiant)

  - **sortie** : **authentication_models.sqlalchemy_model**

- `create_token` : créer un token
  - **paramètres** :
    - data : **dict**

    - token_type: TokenType

    - expires_delta : **timedelta|None**

  - **sortie** : **dict**

- `refresh_token` : rafraichi un token d'acces par un token de rafraichissement
  - **paramètres** :
    - session : **ElrahSession**
    - refresh_token_data : **RefreshToken**

  - **sortie** : dictionnaire conforme au modèle **AccessToken**

- `get_sub_from_token` : valide le token via `AuthHandler` et retourne son sujet.

- `get_token_duration` : retourne la durée configurée du type de jeton en millisecondes.

- `build_login_token` : construit la paire de jetons d'accès et de rafraîchissement.

- `get_user_by_sub` : retrouve un utilisateur par identifiant, email ou nom d'utilisateur (`sub`, `session`).

- `is_authorized` : vérifie un rôle ou un privilège pour le sujet indiqué.

- `is_existing_user` : vérifie si un utilisateur correspondant au sujet existe.

- `check_authorizations` : vérifie des authorizations suivant des roles ou privilèges en retournant un objet **callable** qui sera utilisé comme dépendence
  - **paramètres** :
    - privileges_name: **Optional[list[str]]**

    - roles_name : **Optional[list[str]]**

  - **sortie** : **callable**

- `check_authorization` : vérifie une autorisation suivant un role ou un privilège en retournant un objet **callable** qui sera utilisé comme dépendence
  - **paramètres** :
    - privilege_name: **str | None**

    - role_name : **str | None** (un seul des deux paramètres doit être fourni)

  - **sortie** : **callable**

- `read_one_user` : méthode lire un utilisateur à partir de son id , son email ou de son username .
  - **paramètres** :
    - session : **ElrahSession**
    - sub : **str**

  - **sortie** : **authentication_models.sqlalchemy_model**

- `change_password` : méthode pour changer le mot de passe d'un utilisateur
  - **paramètres** :
    - session : **ElrahSession**
    - sub : **str**
    - current_password : **str**
    - new_password : **str**

- `change_user_state` : méthode pour changer le statut d'activité d'un utilisateur
  - **paramètres** :
    - pk : la clé primaire
    - session : **ElrahSession**

### **2.3.4 Sous module `authentication_router_provider`**

Ce sous module définit la classe AuthenticationRouterProvider pour gérer le routage de l'authentification

- **`Attributs`** :
  - authentication : **AuthenticationManager**

  - read_with_relations : **bool** (défaut `False`)

  - roles : **Optional[list[str]]**

  - privileges : **Optional[list[str]]**

  - router : **APIRouter**

- **`Methodes`**
  - `__init__`
    - **parametres** :
      - authentication : **AuthenticationManager**

      - read_with_relations : **bool** (défaut `False`)

      - roles : **Optional[list[str]]**

      - privileges : **Optional[list[str]]**

  - `get_auth_router ` : renvoie un router configurable pour l'authentification
    - **paramètres** :
      - init_data : **list[RouteConfig]** = `USER_AUTH_CONFIG_ROUTES`

      - authorizations : **Optional[list[AuthorizationConfig]]**

      - exclude_routes_name: **Optional[list[DefaultRoutesName]]**

      - response_model_configs : **Optional[list[ResponseModelConfig]]**

    - **sortie** : APIRouter

Le routeur retourné porte déjà le préfixe `/auth`; ajoutez-le à FastAPI sans lui ajouter une seconde fois ce préfixe.

### **2.3.5 Sous module `auth_handler`**

`AuthHandler` reçoit `ElrahSettings`, encode les JWT avec `jwt_encode` et les valide avec `validate_token`. Les classes concrètes `Oauth2PasswordBearerHandler` et `HttpBearerHandler` prennent aussi un schéma de sécurité et exposent `get_access_token` comme dépendance FastAPI. `get_current_user_sub` est une dépendance qui valide le jeton et renvoie son sujet.

## **2.4 Sous module `otp_setup`**

Ce module comporte des utilitaires pour OTP .

### **2.4.1 Sous module `schemas`**

Ce sous module comporte des schemas pour OTP .

- `OTPVerification` :
  - otp : **str**

  - temp_token : **str**

### **2.4.2 Sous module `otp_auth`**

Ce sous module comporte les classes `OTPAuthManager` et `OTPAuthRouterProvider`

- `OTPAuthManager`

- **méthodes**
  - `__init__` :
    - **paramètres** :
      - session_manager : **SessionManager**
      - authentication_models: CrudModels
      - redis: **Redis**
      - auth_handler : **AuthHandler**


- `generate_otp` : une méthode qui genère un code OTP que vous pouvez adapter à vos besoins.
  - **sortie** : code OTP

- `send_otp_mail` : une méthode qui envoie un code OTP par email que vous pouvez adapter à vos besoins.
  - **paramètres** :
    - user_email : **str**

    - otp : **str**

`OTPAuthRouterProvider` reçoit `otp_authentication: OTPAuthManager`, ainsi que les options `read_with_relations=False`, `roles` et `privileges`.

`OTPAuthRouterProvider.get_auth_router()` ajoute le point d'entrée `POST /auth/login` qui envoie le code et renvoie un `FullTempToken` (le routeur a déjà le préfixe `/auth`). La bibliothèque ne fournit pas de point d'entrée de vérification OTP : l'application doit implémenter cette étape avec `OTPVerification` (`otp`, `temp_token`). Le champ `temp_token` reçoit la valeur `full_temp_token` renvoyée par le login. `OTP_EXPIRE_TIME` est exprimé en millisecondes et Redis utilise cette durée comme TTL.

L'envoi actuel utilise SMTP SSL Gmail (`smtp.gmail.com:465`) avec `SMTP_EMAIL` et un mot de passe d'application dans `SMTP_PASSWORD`.

## **2.5. Module `authorization`**

Ce module contient des classes et des fonctions utilisées pour l'autorisation.

### 2.5.1. Sous module `base_meta_model`

Ce sous module contient des models Meta pour définir les models liés à l'authorization et pour lire partiellement des données .

- `MetaAuthorization` : classe pour définir les models SQLAlchemy Role et Privilege
  - id : **mapped_column(Integer)**

  - name : **mapped_column(String)**

  - description : **mapped_column(String)**

  - is_active : **mapped_column(Boolean)**

- `MetaAuthorizationBaseModel(BaseModel)` : champs de lecture partagés par Role et Privilege :
  - name : **str**
  - description : **str**
  - is_active : **bool**

- `MetaAuthorizationReadModel(MetaAuthorizationBaseModel)` : ajoute les champs d'identifiant et de suivi (`id`, dates et `is_deleted`).


### **2.5.2. Sous module `role`**

Ce sous module contient les models SQLAlchemy et classes pydantic pour l'entité Role .

#### **2.5.2.1. Sous module `models`**

- `RoleModel(MetaAuthorization)`

#### **2.5.2.2. Sous module `schemas`**

- `RoleBaseModel(BaseModel)` :
  - name : **str**

  - description : **str**

- `RoleCreateModel(RoleBaseModel)` :
  - is_active : **Optional[bool]** , default: True

- `RoleUpdateModel(RoleBaseModel)` :
  - is_active : **bool**

- `RolePatchModel(BaseModel)`
  - name : **Optional[str]**

  - description : **Optional[str]**

  - is_active : **Optional[bool]**

- `RoleReadModel(MetaAuthorizationReadModel)`

- `RoleFullReadModel(MetaAuthorizationReadModel)`
  - role_privileges : **list[MetaAuthorizationBaseModel]**

  - role_users : **list[RoleUserInRole]**

#### **2.5.2.3. Sous module `meta_models`**

- `RoleUserInRole(BaseModel)`
  - user : **UserInRoleUser**

  - is_active : **bool**

### **2.5.3. Sous module `privilege`**

Ce sous module contient les models SQLAlchemy et classes pydantic pour l'entité Privilege .

#### **2.5.3.1 Sous module `models`**

- `PrivilegeModel(MetaAuthorization)`

#### **2.5.3.2 Sous module `schemas`**

- `PrivilegeBaseModel(BaseModel)`
  - name : **str**

  - description : **str**

- `PrivilegeCreateModel(PrivilegeBaseModel)`:
  - is_active : Optional[bool] , default : True

- `PrivilegeUpdateModel(RoleBaseModel)` :
  - is_active : **bool**

- `PrivilegePatchModel(BaseModel)` :
  - name : **Optional[str]**

  - description : **Optional[str]**

  - is_active : **Optional[bool]**

- `PrivilegeReadModel(MetaAuthorizationReadModel)`

- `PrivilegeFullReadModel(PrivilegeReadModel)` :
  - privilege_roles : **Optional[list[MetaAuthorizationBaseModel]]**

  - privilege_users : **Optional[list[PrivilegeUserInPrivilege]]**

#### **2.5.3.3 Sous module `meta_models`**

- `PrivilegeUserInPrivilege` :
  - `user`: **UserInPrivilegeUser**

  - `is_active` : **bool**

### **2.5.4. Sous module `role_privilege`**

Ce sous module contient les models SQLAlchemy et classes pydantic pour l'entité RolePrivilege .

#### **2.5.4.1. Sous module `models`**

- `RolePrivilegeModel`
  - id : **mapped_column(Integer)**

  - role_id : **mapped_column(Integer)**

  - privilege_id : **mapped_column(Integer)**

  - is_active : **mapped_column(Boolean)**

#### **2.5.4.2. Sous module `schemas`**

- `RolePrivilegeCreateModel(BaseModel)`
  - role_id : **int**

  - privilege_id : **int**

  - is_active : **bool**, défaut `True`

- `RolePrivilegeUpdateModel(BaseModel)`
  - role_id : **int**

  - privilege_id : **int**

  - is_active : **bool**

- `RolePrivilegePatchModel(BaseModel)`
  - role_id : **Optional[int]**

  - privilege_id : **Optional[int]**

  - is_active : **Optional[bool]**

- `RolePrivilegeReadModel(RolePrivilegeCreateModel)`
  - id : **int**

- `RolePrivilegeFullReadModel(BaseModel)`
  - id : **int**

  - role : **MetaAuthorizationBaseModel**

  - privilege : **MetaAuthorizationBaseModel**

### **2.5.5. Sous module `user_privilege`**

Ce sous module contient les models SQLAlchemy et classes pydantic pour l'entité UserPrivilege .

#### **2.5.5.1 Sous module `models`**

- `UserPrivilegeModel`
  - id : **mapped_column(Integer)**

  - user_id : **mapped_column(Integer)**

  - privilege_id : **mapped_column(Integer)**

  - is_active : **mapped_column(Boolean)**

#### **2.5.5.2 Sous module `schemas`**

- `UserPrivilegeCreateModel(BaseModel)`
  - user_id : **int**

  - privilege_id : **int**

  - is_active : **Optional[bool]** , default : True

- `UserPrivilegeUpdateModel(BaseModel)`
  - user_id : **int**

  - privilege_id : **int**

  - is_active : **bool**

- `UserPrivilegePatchModel(BaseModel)`
  - user_id : **Optional[int]**

  - privilege_id : **Optional[int]**

  - is_active : **Optional[bool]**

- `UserPrivilegeReadModel(UserPrivilegeCreateModel)`
  - id : **int**

- `UserPrivilegeFullReadModel(BaseModel)`
  - id : **int**

  - user : **UserInUserPrivilege**

  - privilege : **MetaAuthorizationBaseModel**
  - is_active : **bool**

#### **2.5.5.3. Sous module `meta_models`**

- `UserPrivilegeInUser(BaseModel)` : représente le privilège et son état dans la réponse complète d'un utilisateur.
  - privilege : **MetaAuthorizationBaseModel**
  - is_active : **bool**

`UserInUserPrivilege` est le modèle utilisateur partiel défini dans `user.schemas` et utilisé par `UserPrivilegeFullReadModel`.

### **2.5.6. Sous module `user_role`**

Ce sous module contient les models SQLAlchemy et classes pydantic pour l'entité UserRole .

#### **2.5.6.1 Sous module `models`**

- `UserRoleModel`
  - id : **mapped_column(Integer)**

  - user_id : **mapped_column(Integer)**

  - role_id : **mapped_column(Integer)**

  - is_active : **mapped_column(Boolean)**

#### **2.5.6.2 Sous module `schemas`**

- `UserRoleCreateModel(BaseModel)`
  - user_id : **int**

  - role_id : **int**

  - is_active : **Optional[bool]** , default : True

- `UserRoleUpdateModel(BaseModel)`
  - user_id : **int**

  - role_id : **int**

  - is_active : **bool**

- `UserRolePatchModel(BaseModel)`
  - user_id : **Optional[int]**

  - role_id : **Optional[int]**

  - is_active : **Optional[bool]**

- `UserRoleReadModel(UserRoleCreateModel)`
  - id : **int**

- `UserRoleFullReadModel(BaseModel)`
  - id : **int**

  - user : **UserInUserRole**

  - role : **MetaAuthorizationBaseModel**

  - is_active : **bool**

#### **2.5.6.3. Sous module `meta_models`**

- `UserRoleInUser(BaseModel)` :
  - role : **MetaAuthorizationBaseModel**

  - is_active : **bool**

## **2.6. Module `middleware`**

Ce module regroupe toute la gestion des middelwares .

### **2.6.1. Sous module `models`**

Ce sous module définit les modèles de base `MetaLogModel` et `MetaLogReadModel`, à étendre dans le projet pour créer ses propres modèles de log.

`MetaLogModel`:

**Attributs prédéfinis**:

- id : **mapped_column(Integer)**

- status_code :**mapped_column(Integer)**

- method : **mapped_column(String)**

- url : **mapped_column(String)**

- error_message : **mapped_column(Text)**

- date_created : **mapped_column(DateTime)**

- process_time : **mapped_column(Numeric)**

- remote_address: **mapped_column(String)**

`MetaLogReadModel`:

**Attributs prédéfinis**:

- id : **int**

- status_code : **int**

- method : **str**

- url : **str**

- error_message : **str**

- date_created : **datetime**

- process_time : **float**

- remote_address: **str**

### **2.6.2 Sous module `log_middleware`**

Ce sous module définit la classe **`LoggerMiddleware`** comme middleware de logs .

- `__init__`
  - **paramètres** :
    - `app`
    - `middleware_helper` : **MiddlewareHelper | None**

### **2.6.3. Sous module `error_middleware`**

Ce sous module définit la classe **`ErrorHandlingMiddleware`** comme middleware de gestion d'erreur .

- `__init__`
  - **paramètres** :
    - `app`
    - `middleware_helper` : **MiddlewareHelper | None**

### **2.6.4. Sous module `crud_middleware`**

ce sous module définit les methodes pour sauvegarder les logs .

- **`save_log`** : enregistre les logs
  - **paramètres**:
    - **request** : Request

    - **LogModel**

    - **session_manager** : SessionManager

    - **call_next**: Optional

    - **error** : Optional[str]

    - **response** : Optional[Response]

    - **websocket_manager**: Optional[ConnectionManager]
    - **authentication**: Optional[AuthenticationManager]

- **sortie**: **Response**

- **`get_response_and_process_time`** : renvoie le temps de la requete et la reponse .
  - **paramètres**:
    - **request**: Request

    - **response** : Response

    - **call_next**: Optional

- **\_to_bytes** : conversion to bytes

- **`read_response_body`** : **renvoie une chaine de caractère contenant la partie du detail du body si elle existe du corps de la requête**
  - **paramètres**:
    - **response** : Response

- **paramètres**: **str**

- **`recreate_async_iterator`** : **recree un nouvel itérateur pour la requete**
  - `paramètres`:
    - **body** : bytes

`MiddlewareHelper` regroupe le modèle de log et les gestionnaires de session, WebSocket et authentification. Son constructeur accepte `LogModel`, `session_manager`, `websocket_manager` et `authentication`; si `authentication` est fourni, son gestionnaire de session est utilisé.

## 2.7. **Module `user`**

Ce module comporte toute la gestion des utilisateurs

### **2.7.1. Sous module `model`**

Ce sous module comporte le model `User` utilisé dans le système d'authentification.

**`UserModel`**

`Attributs`:

- id : **mapped_column(Integer)**

- email : **mapped_column(String)**

- username : **mapped_column(String)**

- password : **mapped_column(String)**

- lastname : **mapped_column(String)**

- firstname : **mapped_column(String)**

- date_created : **mapped_column(DateTime)**

- date_updated : **mapped_column(DateTime)**

- date_deleted : **mapped_column(DateTime)**

- is_deleted : **mapped_column(Boolean)**

- is_active : **mapped_column(Boolean)**

- attempt_login : **mapped_column(Integer)**

- MAX_ATTEMPT_LOGIN = None par défaut; la configuration d'authentification peut le définir depuis `USER_MAX_ATTEMPT_LOGIN`.

- PasswordHasher

**`Methodes`** :

- `try_login` :
  tente de connecter un utilisateur et mets à jour attempt_login en fonction .
  - **paramètres** :
    - is_success : **bool**

  - **sortie** : aucune; met à jour le compteur et peut désactiver l'utilisateur.

- `check_password` : permet de vérifier le mot de passe.
  - **paramètres** :
    - password : **str**

  - **sortie** : **bool**

- `change_user_state` : permet de changer le statut d'activité .

- `has_role` : permet de vérifier si l'utilisateur a un role
  - **paramètres** :
    - role_name : **str**

  - **sortie** : `True` si le rôle est présent; sinon lève l'exception de permissions insuffisantes.

- `has_permission`: permet de vérifier si l'utilisateur a un privilege dans ses privileges personnels
  - **paramètres** :
    - privilege_name : **str**

  - **sortie** : **bool**

- `has_privilege` : permet de vérifier si l'utilisateur a un privilege que ce soit par son role ou ses privileges personnels
  - **paramètres** :
    - privilege_name : **str**

  - **sortie** : `True` si le privilège est présent; sinon lève l'exception de permissions insuffisantes.

### **2.7.2. Sous module `schemas`**

Ce sous module rassemble les classes pydantics liées à `User` pour la validation

**`Schémas de validation utilisateur`** :

**Limitation de l'implémentation actuelle** : `UserCreateModel`, `UserPatchModel` et `UserUpdateModel` ne dérivent pas de `BaseModel`; `UserUpdateModel` ne déclare aucun champ. Ils ne constituent donc pas, dans cet état, des schémas Pydantic utilisables directement comme modèles de requête FastAPI.

- `UserBaseModel(BaseModel)`
  - email : **EmailStr**

  - username : **str**

  - lastname : **str**

  - firstname : **str**

- `UserCreateModel`
  - password : **str**

- `UserUpdateModel` : modèle de mise à jour déclaré sans champs dans l'implémentation actuelle.

- `UserPatchModel`
  - email: **Optional[str]**

  - username: **Optional[str]**

  - lastname: **Optional[str]**

  - firstname: **Optional[str]**

- **`UserReadModel`**
  - id : **int**

  - date_created : **datetime**

  - date_updated : **Optional[datetime]**

  - date_deleted : **Optional[datetime]**

  - is_deleted : **bool**

  - is_active : **bool**

  - attempt_login : **int**

- **`UserFullReadModel(UserReadModel)`**
  - user_roles : **list[UserRoleInUser]**

  - user_privileges : **list[UserPrivilegeInUser]**

- `UserRequestModel` :
  - username : **Optional[str]**

  - email : **Optional[str]**

  - sub : @property **str|None** (username ou email)

- `UserLoginRequestModel(UserRequestModel)` :
  - password : **str**

- `UserChangePasswordRequestModel(UserRequestModel)` :
  - current_password : **str**

  - new_password : **str**

## **2.8. Module `websocket`**

Ce module comporte certaines classes et methodes pour interagir avec des websockets

### **2.8.1. Sous module `connection_manager`**

Contient la classe `ConnectionManager` (`elrahapi.websocket.connection_manager`) pour gérer les connexions WebSocket.

**methodes**:

- **connect** : permet de connecter un websocket au manager
  - **paramètres:**
    - websocket : WebSocket

- **disconnect** : permet de déconnecter un websocket
  - **paramètres:**
    - websocket : WebSocket

- **broadcast** : permet de diffuser un message
  - **paramètres:**
    - message : **str**

- **send_message** : permet d'envoyer un message
  - **paramètres:**
    - sender_websocket : WebSocket

    - message : **str**

Toutes les méthodes de connexion et d'envoi (`connect`, `disconnect`, `send_message`, `broadcast`) sont asynchrones et doivent être appelées avec `await`.

### **2.8.2. Sous module `chat_manager`**

`ChatConnectionManager` gère des salons et leurs utilisateurs. Ses opérations principales sont `create_room`, `connect`, `disconnect`, `broadcast` et `send_private_message`; les méthodes d'envoi et de connexion sont asynchrones.

## **2.9. Module `crud`**

Ce module comporte des classes methodes et autres utilitaires pour automatiser la création des cruds.

### 2.9.1. **Sous module `crud_forgery`**

Ce sous module comporte la classe CrudForgery pour générer des cruds de base .

**`CrudForgery`**:

- **`__init__`** :
  - **paramètres** :
    - crud_models : **CrudModels**
    - session_manager : **SessionManager**

- **`create`** :
  - **paramètres** :
    - `session`: **ElrahSession**
    - `create_obj`: **CreatePydanticModel**

  - **sortie** : **SQLAlchemyModel**

- **`bulk_create`** : permet de créer plusieurs entités
  - **paramètres** :
    - `session`: **ElrahSession**
    - `create_obj_list`: **list[CreatePydanticModel]**

  - **sortie** : **list[SQLAlchemyModel]**

- **`count`** :
  - **paramètres** : `session: ElrahSession`, `with_deleted: bool | None = None`
  - **sortie** : **CountModel**

- **`read_all`** :
  - **paramètres** :
    - `filters`: **dict[str, Any]**
    - `session`: **ElrahSession**
    - `skip`: **int | None** (défaut `0`)
    - `limit`: **int | None**

  - **sortie** : **list[SQLAlchemyModel]**

- **`read_one`** :
  - **paramètres** :
    - `session` : **ElrahSession**
    - `pk` : **Any**
    - `with_deleted`: **bool** (défaut `False`)

  - **sortie** : **SQLAlchemyModel**

- **`update`** :
  - **paramètres** :
    - `session`: **ElrahSession**
    - `pk`: **Any**
    - `update_obj`: **UpdatePydanticModel | PatchPydanticModel**
    - `is_full_update`: **bool** , True pour une mise à jour totale et False pour une mise à jour partielle

  - **sortie** : **SQLAlchemyModel**

- **`delete`** :
  - **paramètres** :
    - `session` : **ElrahSession**
    - `pk` : **Any**

  - **sortie** : **Reponse avec status code 204**

- **`bulk_delete`** : permet de faire plusieurs suppression d'entités
  - **paramètres** :
    - `session`: **ElrahSession**
    - `pk_list`: **BulkDeleteModel**

  - **sortie** : **Reponse avec status code 204**

- **`soft_delete`** et **`bulk_soft_delete`** : suppression logique individuelle ou multiple; leurs arguments sont respectivement `session`/`pk` et `session`/`pk_list`.

### **2.9.2 Sous module `crud_models`**

Ce sous module definit CrudModels qui définit l'ensemble des classes et informations sur une entité

- `__init__`:
  - `entity_name`: **str**

  - `primary_key_name`: **str**

  - `SQLAlchemyModel` : **Type** , Le model SQLAlchemy de l'entité.

  - `CreateModel` : Optional[Type[BaseModel]] , Le model Pydantic pour la création .

  - `UpdateModel` : Optional[Type[BaseModel]] , Le model Pydantic pour la mise à jour totale.

  - `PatchModel` : Optional[Type[BaseModel]], Le model Pydantic pour la mise à jour partielle.

  - `ReadModel` : Optional[Type[BaseModel]], Le model Pydantic pour la lecture partielle.

  - `FullReadModel` : Optional[Type[BaseModel]], Le model Pydantic pour la lecture complète.

- **`get_pk`** : retourne la colonne de clé primaire .

- **`get_attr`** :

- **paramètre** : attr_name : **str**

- **sortie** : **Column**

### **2.9.3. `Sous module bulk_models`**

Ce sous module définit des classes pour les opérations en masse .

- **`BulkDeleteModel`** : pour la suppression multiple
  - delete_list : **list**

## **2.10. Module `router`**

Ce module comporte des classes methodes et autres utilitaires pour automatiser la création des routeurs.

### **2.10.1. Sous module `route_config`**

Ce sous-module comporte la classe `RouteConfig`. `DefaultRouteConfig`, `ResponseModelConfig` et `AuthorizationConfig` sont définies dans `route_additional_config`.

- **`DefaultRouteConfig`**
  - `__init__` :
    - **paramètres**
      - summary : **str**

      - description : **str**

- **`RouteConfig`**

- `__init__` :
  - **paramètres**:
    - `route_name`: **RoutesName** (`DefaultRoutesName` ou `RelationRoutesName`)

    - `route_path`: **Optional[str]**

    - `summary`: **Optional[str]**

    - `description`: **Optional[str]**

    - `is_activated`: **bool** , default : `False`

    - `is_protected`: **bool** , default : `False`

    - `roles` : **Optional[list[str]]**

    - `privileges` : **Optional[list[str]]**

    - `dependencies` : **Optional[list[Callable[...,Any]]]**

    - `read_with_relations` : **Optional[bool]**

    - `response_model` : Optional[Any]

- `get_authorizations` : retourne une liste de callable utilisable comme dépendance pour l'authorization
  - **paramètres** :
    - authentication : **AuthenticationManager**

  - **sortie** : **list[callable]**

- `validate_route_path` : permet de gérer les valeurs de route_path en fonction de route_name
  - **paramètres** :
    - route_name : **RoutesName**

    - route_path : **Optional[str]**

  - **sortie** : **str**

- **`AuthorizationConfig`**
  - `__init__` :
    - **paramètres** :

    - route_name : **RoutesName**

    - roles : **Optional[list[str]]**

    - privileges : **Optional[list[str]]**

- **`ResponseModelConfig`**
  - `__init__` :
    - **paramètres** :

    - route_name : **RoutesName**

    - read_with_relations : **Optional[bool]**

    - response_model : **Optional[Type[BaseModel]]**

### **2.10.2 Sous module `route_namespace`**

Ce sous module comporte des Constantes et classes réutilisables dans le contexte du routage .

- **`class TypeRoute `** : **(str,Enum)** , définit les types de routes : **PUBLIC** et **PROTECTED**

- **`DEFAULT_ROUTES_CONFIGS`** : **dict[DefaultRoutesName,DEFAULT,ROUTE_CONFIG]** , contient une configuration de base pour définir les routes par défaut .

- **`ROUTES_PUBLIC_CONFIG`** : **list[RouteConfig]** ,contient une liste de RouteConfig pour les routes par défaut publics ou non protégés .

- **`ROUTES_PROTECTED_CONFIG`**: **list[RouteConfig]** , contient une liste de RouteConfig pour les routes par défaut protégés .

- **`USER_AUTH_CONFIG`** : **dict[DefaultRoutesName,RouteConfig]** , contient un dictionnaire de nom de route et de RouteConfig pour les routes par défaut liés à l'authentification d'un utilisateur .

- **`USER_AUTH_CONFIG_ROUTES`** : **list[RouteConfig]** , contient toutes les RouteConfig définit par `USER_AUTH_CONFIG_ROUTES`

### **2.10.3. Sous module `router_routes_name`**

Ce sous module définit notament des classes contenant les définitions des noms des routes

- `DefaultRoutesName` : **(str,Enum)** , contient les définitions des noms des routes définies par le routage .

- `DEFAULT_DETAIL_ROUTES_NAME` : **list** , définit les routes de detail

- `DEFAULT_ROUTES_NAME` : **list** , définit les noms des routes CRUD par défaut

### **2.10.4. Sous module `router_provider`**

Ce sous module comporte la classe CustomRouterProvider pour configurer un routeur .
`CustomRouterProvider`

- `__init__` :
  - **paramètres**:
    - `prefix`: **str**

    - `tags`: **list[str | Enum]**

    - `authentication` : **Optional[AuthenticationManager]**

    - `crud` : **CrudForgery**

    - `roles` : **Optional[list[str]]**

    - `privileges `: **Optional[list[str]]**

    - `read_with_relations` : **bool**

    - `relations` : **Optional[list[BaseRelationship]]**

- **`get_public_router`** : renvoie un router avec la configuration de `ROUTES_PUBLIC_CONFIG`
  - **paramètres**:

  - exclude_routes_name : **Optional[list[DefaultRoutesName]]**

  - response_model_configs: Optional[list[ResponseModelConfig]]

- **`get_protected_router`** : renvoie un routeur avec la configuration de `ROUTES_PROTECTED_CONFIG` et exige `authentication`.
  - **paramètres**:
    - exclude_routes_name : **Optional[list[DefaultRoutesName]]**

    - authorizations: **Optional[list[AuthorizationConfig]]**

    - response_model_configs: Optional[list[ResponseModelConfig]]

- **`get_custom_router_init_data`** : renvoie une liste de configurations de routes personnalisés
  - **paramètres** :
    - init_data : **Optional[list[RouteConfig]]**

    - route_names : **Optional[list[DefaultRoutesName]]**

    - `is_protected`: **TypeRoute** (requis)

  - **sortie** : list[RouteConfig]

- **`get_custom_router`** : retourne un routeur personnalisé public ou protégé via `type_route`
  - **paramètres** :
    - init_data : **Optional[list[RouteConfig]]**

    - routes_name : **Optional[list[DefaultRoutesName]]**

    - exclude_routes_name : **Optional[list[DefaultRoutesName]]**

    - authorizations: **Optional[list[AuthorizationConfig]]**

    - response_model_configs: Optional[list[ResponseModelConfig]]

    - type_route : **TypeRoute** (défaut `TypeRoute.PUBLIC`)

  - **sortie** : **APIRouter**

- **`get_mixed_router`** : renvoie un routeur avec une configuration personnalisée entre routes publiques et protégées .
  - **Note** : une instance `authentication` est requise.
  - **paramètres**:
    - init_data: **Optional[list[RouteConfig]]**

    - public_routes_name : **Optional[list[DefaultRoutesName]]**

    - protected_routes_name : **Optional[list[DefaultRoutesName]]**

    - exclude_routes_name : **Optional[list[DefaultRoutesName]]**

    - response_model_configs: Optional[list[ResponseModelConfig]]

- **`initialize_router`** : initialise un routeur avec une configuration .
  - **paramètres**:
    - init_data : **list[RouteConfig]**

    - authorizations: **Optional[list[AuthorizationConfig]]**

    - exclude_routes_name : **Optional[list[DefaultRoutesName]]**

    - response_model_configs: Optional[list[ResponseModelConfig]]

### **2.10.5. Sous module `router_crud`**

Ce sous module comporte certaines fonctions utilisées dans le cadre du routage .

- `exclude_route` : permet d'exclure des routes d'une liste de routes
  - **paramètres:**
    - routes : **list[RouteConfig]**

    - exclude_routes_name : **Optional[list[DefaultRoutesName]]**

  - **sortie** : **list[RouteConfig]**

- `get_single_route` : permet d'avoir une configuration par défaut d'une route particulière .
  - **paramètres:**
    - route_name : **DefaultRoutesName**

    - type_route : **Optional[TypeRoute]** (défaut `TypeRoute.PUBLIC`)

  - **sortie** : **RouteConfig**

- `initialize_dependecies` : permet d'initialiser les dépendances à passer à une route (orthographe du nom de fonction dans l'API actuelle).
  - **paramètres:**
    - config : **RouteConfig**

    - authentication : **Authentication**

    - roles : **Optional[list[str]]**

    - privileges : **Optional[list[str]]**

  - **sortie** : **list[Depends]**

- `add_authorizations` : permet d'ajouter des authorizations à des configurations de routes.
  - **paramètres:**
    - route_config : **list[RouteConfig]**

    - authorizations : **list[AuthorizationConfig]**

  - **sortie** : **list[RouteConfig]**

- `format_init_data` : permet de preparer les configurations de routage en excluant des routes et en ajoutant les authorizations.
  - **paramètres:**
    - init_data : **list[RouteConfig]**

    - read_with_relations: **bool**

    - authorizations : **list[AuthorizationConfig]**

    - exclude_routes_name : **Optional[list[DefaultRoutesName]]**

    - authentication: **Optional[AuthenticationManager]**

    - response_model_configs: **Optional[list[ResponseModelConfig]]**

    - roles: **Optional[list[str]]**

    - privileges: **Optional[list[str]] = None**

    - ReadPydanticModel: **Optional[Type[BaseModel]]**

    - FullReadPydanticModel: **Optional[Type[BaseModel]]**

  - **sortie** : **list[RouteConfig]**

- `set_response_models` : permet de préparer les configurations de routage en ajoutant les models de reponses specifiques.

  - **paramètres:**
    - routes_config : **list[RouteConfig]**

    - response_model_configs : **list[ResponseModelConfig] | None**

    - read_with_relations : **bool**

    - ReadPydanticModel : **Type[BaseModel] | None**

    - FullReadPydanticModel : **Type[BaseModel] | None**

  - **sortie** : **list[RouteConfig]**

### **2.10.6. Sous module `relationship`**

Il n'existe pas de classe générique `Relationship`. Les classes concrètes sont `OneToOneRelationship`, `OneToManyRelationship`, `ManyToOneRelationship`, `ManyToManyClassRelationship` et `ManyToManyTableRelationship`; elles héritent de `BaseRelationship`.

Le constructeur commun reçoit `relationship_name`, `second_entity_crud` et, facultativement, les configurations `relations_routes_configs`, `relations_authorizations_configs`, `relations_responses_model_configs`, `default_public_relation_routes_name` et `default_protected_relation_routes_name`. Chaque classe limite les opérations activables via son attribut `RELATION_RULES`.

## 2.11. Module `security`

Ce module définit la gestion de la sécurité .

### 2.11.1 Sous module `secret`

Ce sous module définit des utilitaires pour la sécurité

- `ALGORITHMS_KEY_SIZES` : **dict[str,int]** , un dictionnaire d'algorithmes et de longueur de clé pour définir aléatoirement ces paramètres si ils ne sont pas fournis

- `ALGORITHMS` : **list[str]** , une liste des algorithms de **ALGORITHMS_KEY_SIZES**

- **define_algorithm_and_key** : permet de définir l'algorithme et la clé utilisée pour signé les tokens
  - **parametres** :
    - secret_key : **Optional[str]**

    - algorithm : **Optional[str]**

  - **sortie** : tuple `(algorithm, secret_key)`. Sans arguments, un algorithme autorisé et une clé aléatoires sont choisis; une clé fournie exige aussi un algorithme.

## 2.12. Module `session`

Ce module définit des classes utilitaires pour la gestion des sessions

### 2.12.1 Sous module `session_manager`

Ce sous module définit la classe SessionManager pour gérer les sessions

- `attributs` :
  - `session_maker` : générateur de sessions exposé par `SyncSessionManager` ou `AsyncSessionManager`

- `méthodes` :
  - `yield_session` : renvoie une session
    - sortie : session SQLAlchemy synchrone ou asynchrone selon le gestionnaire

## 2.13. Module `elrahsettings`

Un module qui definit une classe pour les variables d'environnements et autres configurations

### 2.13.1 Sous Module `models`

- `attributs` :
  - `project_name`:str
  - `database`:str
  - `environment` : str
  - `host` : str
  - `database_username`:str
  - `database_password`: SecretStr
  - `database_connector`: str
  - `database_name`: str
  - `database_async_connector`: str
  - `database_server`: str
  - `is_async_env`: bool | None
  - `user_max_attempt_login`: int | None
  - `access_token_expiration`: int | None
  - `refresh_token_expiration`: int | None
  - `temp_token_expiration`: int | None
  - `secret_key`: SecretStr
  - `otp_expire_time`: int | None
  - `smtp_email`: str | None
  - `smtp_password`: SecretStr | None
  - `algorithm`: str
  - `seeders_logs`: str
  - `issuer`: str
  - `audience`: str
  - `redis_url` : str | None
  - `debug` : propriété calculée : True lorsque `environment == "development"`

## 2.14. Module `testclass`

Un module qui definit une classe les tests

### 2.14.1 Sous Module `elrahtest`

Une classe avec des méthodes de classe pour les tests.

- `methodes` :
  - `exclude_dates_from_dict` : pour exclure les dates d'un dict
  - `_add_token_to_headers` : pour ajouter les headers à un token
  - `_update_expected_value` : pour ajouter les dates à un dictionnaires

**note** : on parle des dates (date_created , date_update et date_deleted)

## 2.15. Module `database`

Ce module comporte des classes et utilitaire pour la gestion de base données et de sessions.

### 2.15.1. Sous Module `database_manager`

La classe principale pour la gestion de la base de données `DatabaseManager`

- `__init__` :
  - paramètres :
    - settings: **ElrahSettings**

- `create_session_manager` : crée un gestionnaire de session

- `drop_tables(target_metadata)` : supprime les tables de la bd

- `create_tables(target_metadata)` : crée les tables de la base de données
- `create_async_tables(target_metadata)` : crée les tables dans un environnement asynchrone
- `create_target_metadata(bases)` : rassemble les métadonnées des bases déclaratives

Attributs :

- settings : ElrahSettings
- database_url : str
- sqlalchemy_url : str (database_url+database_name)
- engine : Engine
- async_engine : AsyncEngine
- `create_session_manager()` choisit `SyncSessionManager` ou `AsyncSessionManager` selon `is_async_env`.

### 2.15.2. Sous Module `session_manager`

Ce sous module comporte les gestionnaires de session

#### 2.15.2.1. `UnitOfSession`

une classe pour encapsuler les transactions d'une session.

- méthodes :
  - `__aenter__`
  - `__aexit__` : commit si aucune exception, sinon rollback; ferme ensuite la session.

- attributs :
  - session_manager: **SessionManager**
  - session : ElrahSession

#### 2.15.2.2. `SessionManager`

une classe abstraite pour gérer les sessions

- méthodes :
  - `__init__`

  - `rollback_session`: rollback une session.

- `close_session` : ferme une session

- `commit_session` : valide la session

- `execute_session` : exécute une requête avec le gestionnaire adapté au type de session

- `refresh_object` : rafraichit un objet

- `delete_object` : supprime un objet

- `delete_object_and_commit` : supprime un objet et valide

- `commit_and_refresh_object` :valide une modification et rafraichit un objet

- `get_session` : retourne une session

- `yield_session` : génère une session

Les implémentations sync et async exposent `session_maker` et adaptent ces opérations au type de session.

#### 2.15.2.3. `SyncSessionManager`

Herite de SessionManager

- `__init__` : (self, session_maker: sessionmaker[Session])

#### 2.15.2.4. `AsyncSessionManager`

Herite de SessionManager

- `__init__` : (self, session_maker: async_sessionmaker[AsyncSession])

### 2.15.3 Sous Module `seed_manager`

Les classes pour la gestion des seeds

**Seed**

- `__init__` :
  - paramètres :
    - crud_forgery : **CrudForgery**
    - data: **list[BaseModel]**
    - logger: **Logger**
    - seeders_logs:**str**

- `up`: lance un seeder .

- `down`: rollback un seeder .

- `start`: lance un seeder .

- `run_seed` : démarre un seed

- `get_pks_list` : retour la liste de identifiants des seeds dans les logs.

**SeedManager**
Le gestionnaire de seed

- `__init__` :
  - paramètres :
    - seeds_dict : **dict[str, Seed]**
    - session_manager: **SessionManager**

- `up`: lance les seeders .

- `down`: rollback les seeders .

- `run`: démarre un seeder avec une directive d'action.

- `run_seed_manager` : démarre les seeders

L'ordre d'exécution de `SeedManager` suit l'ordre d'insertion des valeurs dans `seeds_dict`; le rollback parcourt ces mêmes seeders dans l'ordre inverse.
