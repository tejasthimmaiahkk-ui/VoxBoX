# VoxBox documentation

Start with the [project README](../README.md) for an overview.

## Guides

| I want to… | Read |
| --- | --- |
| Build and run the app on my phone | [getting-started.md](getting-started.md) |
| Learn how to use the app | [user-guide.md](user-guide.md) |
| Fix a problem | [troubleshooting.md](troubleshooting.md) |
| Deploy the proxy or build a release APK | [deployment.md](deployment.md) |

## Reference

| Topic | Document |
| --- | --- |
| System design, data flow, algorithms, data model | [architecture.md](architecture.md) |
| Android source, package by package | [android-app.md](android-app.md) |
| Proxy HTTP API | [api.md](api.md) and [`server/openapi.yaml`](../server/openapi.yaml) |
| Settings, environment variables, defaults | [configuration.md](configuration.md) |
| Test strategy and how to run each suite | [testing.md](testing.md) |
| Test plan and field-test procedure | [TEST_PLAN.md](TEST_PLAN.md) |
| What is verified, built-only or planned | [PROJECT_STATUS.md](PROJECT_STATUS.md) |
| The temporary debug log and how to remove it | [TEMPORARY_DEBUG_LOG.md](TEMPORARY_DEBUG_LOG.md) |
| Proxy runbook | [`server/OPERATIONS.md`](../server/OPERATIONS.md) |
| Proxy deployment walkthrough | [`server/DEPLOYMENT.md`](../server/DEPLOYMENT.md) |

## Assets

| Folder | Contents |
| --- | --- |
| [`diagrams/print/`](diagrams/print) | Print-quality diagrams used in the report (Graphviz `.dot` sources beside them) |
| [`diagrams/`](diagrams) | Earlier diagram renders |
| [`screenshots/`](screenshots) | Device screenshots of every screen, light and dark |
| [`design/`](design) | UI redesign resources and implementation notes |
| [`assets/`](assets) | Other images (conference certificate) |

## Project history

[`project-history/`](project-history) keeps the development record: the original project guide,
the running log, review handbooks, viva notes and session handoffs. These are historical documents;
file paths inside them predate the November 2026 reorganisation (`VoxBox/` is now `android/`).
