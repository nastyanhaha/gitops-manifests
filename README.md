# Лабораторна робота № 3

## CI/CD-конвеєр на базі GitOps

Навчальний монорепозиторій містить вебзастосунок Spring Boot, конвеєр GitHub Actions, маніфести Kubernetes і конфігурацію встановлення Argo CD через Terraform. Git зберігає бажаний стан застосунку. Після зміни Java-коду конвеєр тестує застосунок, публікує контейнер у GHCR та записує тег образу до `k8s/deployment.yaml`. Argo CD синхронізує ресурси з цим комітом.

## Структура

| Шлях | Призначення |
| --- | --- |
| `src/` | Java-застосунок, параметри та тести |
| `pom.xml`, `Dockerfile` | Збирання JAR і контейнера |
| `.github/workflows/ci-cd.yml` | Тести, публікація образу й оновлення Git |
| `k8s/` | Deployment, Service та Ingress |
| `infra/terraform/` | Встановлення Argo CD через Helm |
| `infra/argocd-application.yaml` | Шаблон застосунку Argo CD |
| `Vagrantfile`, `infra/vagrant/` | Додаткове середовище Ubuntu з Ansible |
| `scripts/` | Оновлення образу та створення Application |
| `demo/` | Локальна демонстрація і запис її результатів |

## Запуск із GitHub і Minikube

Потрібні Git, Python 3, GitHub-репозиторій, Minikube, kubectl і Terraform 1.5 або новіший. Для Minikube потрібен доступний драйвер віртуалізації або контейнерів. Для локального збирання потрібні JDK 21 та Maven 3.6.3 або новіший.

### 1. Опублікувати проєкт

Створіть порожній GitHub-репозиторій із гілкою `main`. Конвеєр потребує можливості публікувати пакет у GHCR і записувати коміти до `main`. Образ має бути доступним для завантаження з кластера, а репозиторій має бути доступним для читання Argo CD. У корені розпакованого проєкту виконайте команди, підставивши свою адресу.

```text
git init --initial-branch=main
git add .
git commit -m "Initial GitOps lab"
git remote add origin https://github.com/OWNER/REPO.git
git push -u origin main
```

У вкладці Actions дочекайтеся завершення `Java CI/CD to GitOps`. У гілці `main` має з’явитися коміт `Deploy image for ...` з новим тегом у Deployment. Перший тег `bootstrap` є заповнювачем і замінюється цим комітом.

### 2. Запустити кластер

Наприклад, із VirtualBox на Windows або Linux.

```text
minikube start --driver=virtualbox --memory=4096 --cpus=2 --addons=ingress
kubectl get nodes
```

Якщо використовується драйвер Docker, команда запуску має вигляд `minikube start --driver=docker --addons=ingress`. За відсутності Ingress можна переглянути застосунок через port-forward нижче.

### 3. Встановити Argo CD

Terraform використовує `~/.kube/config` і контекст `minikube`. Для іншого контексту або шляху передайте змінні `kube_context` і `kubeconfig_path` через параметри Terraform.

```text
terraform -chdir=infra/terraform init
terraform -chdir=infra/terraform apply
python scripts/render_application.py --repo-url https://github.com/OWNER/REPO.git --output infra/argocd-application.generated.yaml
kubectl apply -f infra/argocd-application.generated.yaml
kubectl get application gitops-lab -n argocd
kubectl get pods -n default
```

Після синхронізації очікуються стани `Synced` і `Healthy` та три запущені репліки. Перевірка Git відбувається періодично, тому зміни можуть з’явитися із затримкою.

```text
kubectl port-forward service/gitops-lab 8080:80
```

Відкрийте [http://localhost:8080](http://localhost:8080). JSON доступний за адресою [http://localhost:8080/api/message](http://localhost:8080/api/message). За наявності Ingress маніфест також описує маршрут для `demo.local`.

### 4. Перевірити оновлення

1. Змініть `app.greeting` та `app.release` у `src/main/resources/application.properties`.
2. Зробіть коміт і відправте зміни до `main`.
3. Перевірте результат Actions та новий коміт Deployment.
4. Повторно перегляньте стан Application і відповідь застосунку.

```text
git add src/main/resources/application.properties
git commit -m "Update greeting"
git push origin main
kubectl get application gitops-lab -n argocd
kubectl rollout status deployment/gitops-lab
```

Для зміни кількості реплік змініть `replicas` у Deployment та відправте коміт до `main`. Зміни лише в `k8s/` не запускають повторне збирання образу. Повернення попередньої версії можна виконати новим комітом, що повертає попередній тег образу.

## Додатковий варіант із Vagrant

За наявності VirtualBox, Vagrant і доступної віртуалізації команда `vagrant up` створює Ubuntu 22.04 та запускає Ansible. Плейбук встановлює Docker, Minikube, kubectl і Terraform. Увійдіть командою `vagrant ssh`. За наявності доступу користувача VM до Docker запустіть Minikube та виконайте кроки встановлення Argo CD. Для Terraform зручно скопіювати `/vagrant/infra/terraform` до каталогу в домашній директорії VM і працювати з копією. Решта файлів доступна в `/vagrant`.

## Локальна демонстрація без кластера

```text
mvn -B clean verify
python -m unittest discover -s tests -v
python demo/run_demo.py --evidence demo/evidence-local.json
```

Демонстрація створює тимчасовий Git-репозиторій і його bare-копію, двічі збирає JAR та передає коміти через Git bundle. Локальна модель читає Deployment із Git і запускає окремі JVM-процеси. Вона перевіряє зміну версії, відновлення зупиненого процесу, зміну кількості реплік і повернення першої версії. Позначення `local/gitops-lab:SHA` посилаються на локальні JAR-файли. Цей режим не запускає Docker, Kubernetes, GitHub Actions або Argo CD.

Запис фактичного запуску збережено у `demo/evidence.json`. Сценарій прибирає тимчасові репозиторії та зупиняє створені ним процеси після завершення.

## Додаткові інтеграції

За наявності `SLACK_WEBHOOK_URL` у сховищі секретів GitHub Actions конвеєр надсилає до Slack результат і посилання на запуск. Сповіщення є необов’язковим. Інтеграцію SonarCloud у цьому варіанті не підключено. Перевірку поведінки виконують тести Maven і Python.

## Матеріали

- Лекція «Тема 6.3 CICD-конвеєр на базі GitOps», слайди 4, 20–26, 30–41 і 65–77.
- [Spring Boot](https://spring.io/guides/gs/spring-boot/)
- [Argo CD Automated Sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)
- [GitHub Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [Terraform Helm provider 2.17.0](https://registry.terraform.io/providers/hashicorp/helm/2.17.0/docs)
- [Minikube VirtualBox driver](https://minikube.sigs.k8s.io/docs/drivers/virtualbox/)
