import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class FrontendLineDogRegressionTests(unittest.TestCase):
    def setUp(self):
        self.avatar = (
            ROOT / "src" / "components" / "desktop" / "LineDogAvatar.tsx"
        ).read_text(encoding="utf-8")
        self.animation_manifest = (
            ROOT / "src" / "components" / "desktop" / "lineDogAnimations.ts"
        ).read_text(encoding="utf-8")
        self.pet_store = (ROOT / "src" / "stores" / "petStore.ts").read_text(
            encoding="utf-8"
        )
        self.pet_management = (
            ROOT / "src" / "components" / "pet-mgmt" / "PetManagement.tsx"
        ).read_text(encoding="utf-8")

    def test_enthusiastic_copies_use_maimai_prefix_classifier(self):
        self.assertIn(
            "return petId.startsWith('dog_enthusiastic_') ? 'maimai' : 'tuanzai'",
            self.animation_manifest,
        )
        self.assertNotIn("petId === 'dog_enthusiastic_01'", self.avatar)
        self.assertIn("const pet = getLineDogPetName(petId)", self.avatar)

    def test_line_dog_gif_assets_exist_for_both_pets(self):
        for pet in ("tuanzai", "maimai"):
            for state in ("idle", "happy", "sad", "think"):
                asset = ROOT / "public" / "line-dogs" / pet / f"{state}.gif"
                self.assertTrue(asset.is_file(), asset)
                self.assertIn(f"/line-dogs/{pet}/{state}.gif", self.animation_manifest)

    def test_patrol_drag_and_interaction_assets_exist(self):
        for state in ("drag", "interact"):
            asset = ROOT / "public" / "line-dogs" / "shared" / f"{state}.gif"
            self.assertTrue(asset.is_file(), asset)

        self.assertIn("patrol:", self.animation_manifest)
        self.assertIn("drag: '/line-dogs/shared/drag.gif'", self.animation_manifest)
        self.assertIn(
            "interact: '/line-dogs/shared/interact.gif'",
            self.animation_manifest,
        )

    def test_side_edges_use_climb_animation_without_a_top_patrol_edge(self):
        motion = (
            ROOT / "src" / "components" / "desktop" / "petMotion.ts"
        ).read_text(encoding="utf-8")
        sprite = (
            ROOT / "src" / "components" / "desktop" / "PetSprite.tsx"
        ).read_text(encoding="utf-8")

        self.assertNotIn("| 'top'", motion)
        self.assertIn("visualState = 'climb'", sprite)
        self.assertIn("climb:", self.animation_manifest)

    def test_desktop_pets_wire_patrol_drag_return_and_interaction(self):
        sprite = (
            ROOT / "src" / "components" / "desktop" / "PetSprite.tsx"
        ).read_text(encoding="utf-8")
        canvas = (
            ROOT / "src" / "components" / "desktop" / "DesktopCanvas.tsx"
        ).read_text(encoding="utf-8")

        self.assertIn("phase === 'dragged' ? 'drag'", sprite)
        self.assertIn("phase === 'interacting' ? 'interact'", sprite)
        self.assertIn("nearestPerimeterPoint", sprite)
        self.assertIn("requestAnimationFrame", sprite)
        self.assertIn("canPetsInteract", canvas)
        self.assertIn("interactionToken", canvas)

    def test_patrol_bursts_are_randomized_per_pet(self):
        sprite = (
            ROOT / "src" / "components" / "desktop" / "PetSprite.tsx"
        ).read_text(encoding="utf-8")

        self.assertIn("createPatrolBurst", sprite)
        self.assertIn("createRestDuration", sprite)
        self.assertNotIn("const PATROL_SPEED =", sprite)

    def test_pet_sprite_uses_each_line_dog_sprite_sheet_default_facing(self):
        sprite = (
            ROOT / "src" / "components" / "desktop" / "PetSprite.tsx"
        ).read_text(encoding="utf-8")

        self.assertIn("getLineDogDefaultFacing", sprite)
        self.assertIn("getLineDogDefaultFacing(pet.petId)", sprite)

    def test_desktop_ui_only_shows_pets_until_the_user_requests_controls(self):
        sprite = (
            ROOT / "src" / "components" / "desktop" / "PetSprite.tsx"
        ).read_text(encoding="utf-8")
        app = (ROOT / "src" / "App.tsx").read_text(encoding="utf-8")

        self.assertNotIn('className="pet-emotion-badge"', sprite)
        self.assertNotIn('className="pet-name"', sprite)
        self.assertIn("visibleReply", sprite)
        self.assertIn("4000", sprite)
        self.assertIn("toolbar-hotspot", app)
        self.assertIn("scheduleToolbarHide", app)
        self.assertNotIn("connection-status", app)
        self.assertNotIn("<PetConversationView", app)

    def test_chat_panel_temporarily_disables_window_mouse_passthrough(self):
        panel = (
            ROOT / "src" / "components" / "chat" / "ChatPanel.tsx"
        ).read_text(encoding="utf-8")

        self.assertIn("setIgnoreMouseEvents(false)", panel)
        self.assertIn("setIgnoreMouseEvents(true)", panel)

    def test_chat_panel_uses_line_dog_identity_and_warm_card_styles(self):
        app = (ROOT / "src" / "App.tsx").read_text(encoding="utf-8")
        panel = (
            ROOT / "src" / "components" / "chat" / "ChatPanel.tsx"
        ).read_text(encoding="utf-8")
        bubble = (
            ROOT / "src" / "components" / "chat" / "ChatBubble.tsx"
        ).read_text(encoding="utf-8")
        input_component = (
            ROOT / "src" / "components" / "chat" / "ChatInput.tsx"
        ).read_text(encoding="utf-8")
        global_css = (ROOT / "src" / "styles" / "global.css").read_text(
            encoding="utf-8"
        )

        self.assertIn("petNames={petNames}", app)
        self.assertIn("getLineDogPetName", panel)
        self.assertIn("lineDogAnimations", panel)
        self.assertIn("className=\"chat-header-avatar-image\"", panel)
        self.assertIn('title="关闭对话"', panel)
        self.assertIn("petNames: Record<string, string>", bubble)
        self.assertIn("message.targetPetId", bubble)
        self.assertIn("bubble-speaker", bubble)
        self.assertIn("bubble-target", bubble)
        self.assertIn("#f47f78", panel.lower())
        self.assertIn("#fffaf0", panel.lower())
        self.assertIn("#f47f78", input_component.lower())
        self.assertIn("#fffaf0", global_css.lower())

    def test_settings_panel_temporarily_disables_window_mouse_passthrough(self):
        panel = (
            ROOT / "src" / "components" / "settings" / "SettingsPanel.tsx"
        ).read_text(encoding="utf-8")

        self.assertIn("setIgnoreMouseEvents(false)", panel)
        self.assertIn("setIgnoreMouseEvents(true)", panel)

    def test_settings_growth_tab_loads_persistent_profiles_on_demand(self):
        panel = (
            ROOT / "src" / "components" / "settings" / "SettingsPanel.tsx"
        ).read_text(encoding="utf-8")
        viewer_path = (
            ROOT / "src" / "components" / "settings" / "GrowthViewer.tsx"
        )

        self.assertIn("type SettingsTab = 'llm' | 'pets' | 'memory' | 'growth' | 'about'", panel)
        self.assertIn("{ id: 'growth'", panel)
        self.assertIn("activeTab === 'growth' && <GrowthViewer", panel)
        self.assertTrue(viewer_path.is_file())
        viewer = viewer_path.read_text(encoding="utf-8")
        self.assertIn("/api/agents/growth/", viewer)
        self.assertIn("useEffect", viewer)
        self.assertIn("petIdsKey", viewer)
        self.assertIn("let active = true", viewer)
        self.assertIn("active = false", viewer)

    def test_toolbar_hide_keeps_mouse_events_enabled_for_open_panels(self):
        app = (ROOT / "src" / "App.tsx").read_text(encoding="utf-8")

        self.assertIn("interactivePanelOpenRef", app)

    def test_development_tools_are_opt_in(self):
        main = (ROOT / "electron" / "main.ts").read_text(encoding="utf-8")

        self.assertIn("PETPAL_OPEN_DEVTOOLS", main)

    def test_sidecar_timeout_does_not_assume_backend_is_ready(self):
        sidecar = (ROOT / "electron" / "sidecar.ts").read_text(encoding="utf-8")

        self.assertNotIn("assuming ready", sidecar)
        self.assertIn("PetPal backend startup timed out", sidecar)

    def test_sidecar_force_kill_only_targets_the_process_that_was_stopped(self):
        sidecar = (ROOT / "electron" / "sidecar.ts").read_text(encoding="utf-8")

        self.assertIn("const processToStop = pythonProcess", sidecar)
        self.assertIn("pythonProcess === processToStop", sidecar)

    def test_sidecar_startup_timeout_only_targets_the_process_it_spawned(self):
        sidecar = (ROOT / "electron" / "sidecar.ts").read_text(encoding="utf-8")

        self.assertIn("const timedOutProcess = spawnedProcess", sidecar)

    def test_tray_settings_action_is_wired_to_the_renderer(self):
        tray = (ROOT / "electron" / "tray.ts").read_text(encoding="utf-8")
        preload = (ROOT / "electron" / "preload.ts").read_text(encoding="utf-8")
        app = (ROOT / "src" / "App.tsx").read_text(encoding="utf-8")

        self.assertIn("settings:open", tray)
        self.assertIn("onOpenSettings", preload)
        self.assertIn("onOpenSettings", app)

    def test_websocket_cleanup_prevents_reconnect_after_unmount(self):
        hook = (ROOT / "src" / "hooks" / "useWebSocket.ts").read_text(
            encoding="utf-8"
        )

        self.assertIn("disposedRef", hook)
        self.assertIn("scheduleReconnect", hook)

    def test_websocket_queues_messages_while_the_backend_reconnects(self):
        hook = (ROOT / "src" / "hooks" / "useWebSocket.ts").read_text(
            encoding="utf-8"
        )

        self.assertIn("pendingMessagesRef", hook)
        self.assertIn("enqueueBounded", hook)
        self.assertIn("flushQueuedMessages", hook)
        self.assertIn("calculateReconnectDelay", hook)

    def test_websocket_internal_errors_are_reported_without_exception_details(self):
        main = (ROOT / "backend" / "main.py").read_text(encoding="utf-8")
        protocol = (ROOT / "src" / "types" / "wsProtocol.ts").read_text(
            encoding="utf-8"
        )
        app = (ROOT / "src" / "App.tsx").read_text(encoding="utf-8")

        self.assertIn('"type": "server_error"', main)
        self.assertIn("export interface ServerError", protocol)
        self.assertIn("case 'server_error'", app)

    def test_line_dog_animation_manifest_is_preloaded_once_on_startup(self):
        app = (ROOT / "src" / "App.tsx").read_text(encoding="utf-8")
        avatar = (
            ROOT / "src" / "components" / "desktop" / "LineDogAvatar.tsx"
        ).read_text(encoding="utf-8")

        self.assertIn("preloadLineDogAnimations", app)
        self.assertIn("lineDogAnimations", avatar)

    def test_websocket_validates_server_messages_before_updating_the_ui(self):
        hook = (ROOT / "src" / "hooks" / "useWebSocket.ts").read_text(
            encoding="utf-8"
        )

        self.assertIn("isServerMessage", hook)

    def test_pet_sprite_styles_are_shared_instead_of_duplicated_per_pet(self):
        sprite = (
            ROOT / "src" / "components" / "desktop" / "PetSprite.tsx"
        ).read_text(encoding="utf-8")
        global_css = (ROOT / "src" / "styles" / "global.css").read_text(
            encoding="utf-8"
        )

        self.assertNotIn("<style>{`", sprite)
        self.assertIn(".pet-sprite", global_css)

    def test_chat_panel_subscribes_to_message_updates(self):
        app = (ROOT / "src" / "App.tsx").read_text(encoding="utf-8")

        self.assertIn("chatMessages = useChatStore((s) => s.messages)", app)
        self.assertNotIn("useChatStore.getState().getMessages(activePetId)", app)

    def test_simple_click_does_not_enter_drag_recovery(self):
        sprite = (
            ROOT / "src" / "components" / "desktop" / "PetSprite.tsx"
        ).read_text(encoding="utf-8")
        mouse_down = sprite.split("const handleMouseDown", 1)[1].split(
            "useEffect", 1
        )[0]

        self.assertNotIn("setMotionPhase('dragged')", mouse_down)
        self.assertIn("hasExceededDragThreshold", sprite)
        self.assertIn("if (!draggedRef.current) return", sprite)

    def test_resting_pets_do_not_keep_an_animation_frame_loop_alive(self):
        sprite = (
            ROOT / "src" / "components" / "desktop" / "PetSprite.tsx"
        ).read_text(encoding="utf-8")

        self.assertIn("phase !== 'patrolling'", sprite)
        self.assertIn("&& phase !== 'returning'", sprite)
        self.assertIn("&& phase !== 'visiting_window'", sprite)
        self.assertNotIn("phase === 'resting'\n        ||", sprite)

    def test_resting_pets_do_not_force_a_reply_animation(self):
        sprite = (
            ROOT / "src" / "components" / "desktop" / "PetSprite.tsx"
        ).read_text(encoding="utf-8")

        self.assertNotIn("setAnimTick", sprite)
        self.assertNotIn("animTick", sprite)
        self.assertNotIn("visualState = 'speak'", sprite)

    def test_pet_interaction_lock_is_updated_before_react_rerenders(self):
        canvas = (
            ROOT / "src" / "components" / "desktop" / "DesktopCanvas.tsx"
        ).read_text(encoding="utf-8")

        self.assertIn("interactionTokenRef", canvas)
        self.assertIn("interactionTokenRef.current = nextInteractionToken", canvas)

    def test_natural_pet_meetings_request_existing_backend_dialogue_with_an_independent_cooldown(self):
        canvas = (
            ROOT / "src" / "components" / "desktop" / "DesktopCanvas.tsx"
        ).read_text(encoding="utf-8")
        app = (ROOT / "src" / "App.tsx").read_text(encoding="utf-8")

        self.assertIn("onPetsMeet: () => void", canvas)
        self.assertIn("dialogueRequestCooldownUntilRef", canvas)
        self.assertIn("shouldRequestPetDialogue", canvas)
        self.assertIn("PET_DIALOGUE_REQUEST_COOLDOWN_MS", canvas)
        self.assertIn("onPetsMeet()", canvas)
        self.assertIn("handlePetsMeet", app)
        self.assertIn("sendMessage({ type: 'trigger_pet_convo' })", app)
        self.assertIn("onPetsMeet={handlePetsMeet}", app)

    def test_electron_reports_sidecar_startup_failures(self):
        main = (ROOT / "electron" / "main.ts").read_text(encoding="utf-8")

        self.assertIn("showErrorBox", main)
        self.assertIn(".catch((error", main)

    def test_active_window_bridge_exposes_rectangle_only_bounds(self):
        ipc = (ROOT / "electron" / "ipc.ts").read_text(encoding="utf-8")
        preload = (ROOT / "electron" / "preload.ts").read_text(encoding="utf-8")
        active_window = (
            ROOT / "electron" / "activeWindow.ts"
        ).read_text(encoding="utf-8")

        self.assertIn("desktop:getActiveWindowBounds", ipc)
        self.assertIn("getActiveWindowBounds", preload)
        self.assertIn("Promise<Electron.Rectangle | null>", preload)
        self.assertNotIn("GetWindowText", active_window)
        self.assertNotIn("ProcessName", active_window)

    def test_resting_pets_can_temporarily_visit_the_active_window_bottom_edge(self):
        motion = (
            ROOT / "src" / "components" / "desktop" / "petMotion.ts"
        ).read_text(encoding="utf-8")
        sprite = (
            ROOT / "src" / "components" / "desktop" / "PetSprite.tsx"
        ).read_text(encoding="utf-8")

        self.assertIn("| 'visiting_window'", motion)
        self.assertIn("getActiveWindowBounds", sprite)
        self.assertIn("shouldAttemptWindowVisit", sprite)
        self.assertIn("createWindowVisitTarget", sprite)
        self.assertIn("WINDOW_VISIT_PROBE_INTERVAL_MS", sprite)
        self.assertIn("setMotionPhase('visiting_window')", sprite)
        self.assertIn("setMotionPhase('returning')", sprite)

    def test_active_window_visit_ignores_late_ipc_results_after_cleanup(self):
        sprite = (
            ROOT / "src" / "components" / "desktop" / "PetSprite.tsx"
        ).read_text(encoding="utf-8")

        self.assertIn("let visitProbeActive = true", sprite)
        self.assertIn("if (!visitProbeActive", sprite)
        self.assertIn("visitProbeActive = false", sprite)

    def test_resize_keeps_active_window_visit_off_the_perimeter(self):
        sprite = (
            ROOT / "src" / "components" / "desktop" / "PetSprite.tsx"
        ).read_text(encoding="utf-8")

        self.assertIn("if (phaseRef.current === 'visiting_window')", sprite)
        self.assertIn("windowVisitTargetRef.current = clampPosition", sprite)
        self.assertIn("publishSnapshot('visiting_window', nextPosition)", sprite)

    def test_desktop_pets_render_decorative_expression_overlays(self):
        sprite = (
            ROOT / "src" / "components" / "desktop" / "PetSprite.tsx"
        ).read_text(encoding="utf-8")
        overlay_path = (
            ROOT / "src" / "components" / "desktop" / "PetExpressionOverlay.tsx"
        )

        self.assertTrue(overlay_path.is_file())
        overlay = overlay_path.read_text(encoding="utf-8")
        self.assertIn("getPetExpressionOverlay", sprite)
        self.assertIn("<PetExpressionOverlay overlay={expressionOverlay} />", sprite)
        self.assertIn('aria-hidden="true"', overlay)
        self.assertIn("pet-expression-overlay", overlay)

    def test_expression_overlays_are_pointer_transparent_and_reduce_motion(self):
        global_css = (ROOT / "src" / "styles" / "global.css").read_text(
            encoding="utf-8"
        )

        self.assertIn(".pet-expression-overlay", global_css)
        self.assertIn("pointer-events: none", global_css)
        for emotion in ("excited", "sleepy", "anxious", "angry", "bored"):
            self.assertIn(f".pet-expression-{emotion}", global_css)
        self.assertIn("@media (prefers-reduced-motion: reduce)", global_css)
        self.assertIn(".pet-expression-overlay { animation: none; }", global_css)

    def test_desktop_reply_uses_a_safe_preview(self):
        sprite = (
            ROOT / "src" / "components" / "desktop" / "PetSprite.tsx"
        ).read_text(encoding="utf-8")

        self.assertIn("createSafeReplyPreview", sprite)

    def test_package_scripts_do_not_include_forbidden_recursive_delete(self):
        package_json = (ROOT / "package.json").read_text(encoding="utf-8")

        self.assertNotIn("rm -rf", package_json)

    def test_electron_uses_dynamic_petpal_backend_port_and_default_topmost(self):
        sidecar = (ROOT / "electron" / "sidecar.ts").read_text(encoding="utf-8")
        preload = (ROOT / "electron" / "preload.ts").read_text(encoding="utf-8")
        main = (ROOT / "electron" / "main.ts").read_text(encoding="utf-8")
        tray = (ROOT / "electron" / "tray.ts").read_text(encoding="utf-8")
        hook = (ROOT / "src" / "hooks" / "useWebSocket.ts").read_text(
            encoding="utf-8"
        )

        self.assertIn("findBackendPort", sidecar)
        self.assertIn("PETPAL_BACKEND_PORT", preload)
        self.assertIn("PETPAL_BACKEND_PORT", main)
        self.assertIn("alwaysOnTop: true", main)
        self.assertIn("checked: true", tray)
        self.assertIn("始终置顶", tray)
        self.assertIn("getBackendUrl", hook)

    def test_backend_wires_drive_based_proactive_messages(self):
        orchestrator = (
            ROOT / "backend" / "agents" / "orchestrator.py"
        ).read_text(encoding="utf-8")
        agent = (ROOT / "backend" / "agents" / "pet_agent.py").read_text(
            encoding="utf-8"
        )
        main = (ROOT / "backend" / "main.py").read_text(encoding="utf-8")

        self.assertIn("_run_proactive_loop", orchestrator)
        self.assertIn("maybe_generate_proactive_message", orchestrator)
        self.assertIn("DriveEngine", agent)
        self.assertIn("_capture_foresight", agent)
        self.assertIn("/api/agents/drives/{pet_id}", main)

    def test_pet_store_tuanzai_traits_match_backend(self):
        self.assertRegex(
            self.pet_store,
            re.compile(
                r"petId: 'cat_tsundere_01'.*?"
                r"traits: \{ openness: 0\.305, conscientiousness: 0\.7, "
                r"extraversion: 0\.31, agreeableness: 0\.405, neuroticism: 0\.6 \}",
                re.DOTALL,
            ),
        )

    def test_pet_management_tuanzai_traits_match_backend(self):
        self.assertRegex(
            self.pet_management,
            re.compile(
                r"personalityArchetype: 'tsundere'.*?"
                r"traits: \{ openness: 0\.305, conscientiousness: 0\.7, "
                r"extraversion: 0\.31, agreeableness: 0\.405, neuroticism: 0\.6 \}",
                re.DOTALL,
            ),
        )


if __name__ == "__main__":
    unittest.main()
