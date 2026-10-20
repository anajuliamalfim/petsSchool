
<script setup>
import { onMounted, ref } from 'vue';
import { RouterLink, useRoute, useRouter } from 'vue-router';

const API_URL = 'http://localhost:3000';

const route = useRoute();
const router = useRouter();

const pet = ref(null);
const tutor = ref(null);
const carregando = ref(false);
const erro = ref('');

async function carregarPet() {
  carregando.value = true;
  erro.value = '';

  try {
    const idPet = route.params.id;

    const respostaPet = await fetch(
      `${API_URL}/pets/${encodeURIComponent(idPet)}`
    );

    if (!respostaPet.ok) {
      throw new Error('Pet não encontrado.');
    }

    pet.value = await respostaPet.json();

    if (pet.value.tutorId) {
      const respostaTutor = await fetch(
        `${API_URL}/tutores/${encodeURIComponent(pet.value.tutorId)}`
      );

      if (respostaTutor.ok) {
        tutor.value = await respostaTutor.json();
      } else {
        tutor.value = null;
      }
    } else {
      tutor.value = null;
    }
  } catch (e) {
    erro.value = e.message;
  } finally {
    carregando.value = false;
  }
}

async function excluirPet() {
  if (!pet.value) return;

  const confirmou = window.confirm(
    'Deseja realmente excluir este pet?'
  );

  if (!confirmou) return;

  try {
    const resposta = await fetch(
      `${API_URL}/pets/${pet.value.id}`,
      { method: 'DELETE' }
    );

    if (!resposta.ok) {
      throw new Error('Não foi possível excluir o pet.');
    }

    await router.push('/pets');
  } catch (e) {
    erro.value = e.message;
  }
}

onMounted(carregarPet);
</script>

<template>
  <div>
    <header class="mb-4">
      <h1 class="h2 fw-bold">Detalhes do Pet</h1>
      <p class="text-secondary">
        Informações do animal e de seu tutor.
      </p>
    </header>

    <div v-if="erro" class="alert alert-danger">
      {{ erro }}
    </div>

    <div v-if="carregando" class="alert alert-info">
      Carregando dados do pet...
    </div>

    <section v-else-if="pet" class="card">
      <div class="card-header fw-bold">
        Dados do pet
      </div>

      <div class="card-body">
        <p><strong>ID:</strong> {{ pet.id }}</p>
        <p><strong>Nome:</strong> {{ pet.nome }}</p>
        <p><strong>Espécie:</strong> {{ pet.especie }}</p>

        <p v-if="tutor">
          <strong>Tutor:</strong>
          <RouterLink :to="`/tutores/${tutor.id}`">
            {{ tutor.nome }}
          </RouterLink>
        </p>

        <p v-else class="text-secondary">
          Tutor não encontrado.
        </p>

        <div class="d-flex gap-2">
          <RouterLink to="/pets" class="btn btn-secondary">
            Voltar para Pets
          </RouterLink>

          <button
            type="button"
            class="btn btn-danger"
            @click="excluirPet"
          >
            Excluir Pet
          </button>
        </div>
      </div>
    </section>
  </div>
</template>
